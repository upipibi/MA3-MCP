-- Plugin entry: wires settings, auth, the dispatcher and tools to the socket server, runs
-- the server loop as a console Timer task, and handles the pool-button / command arguments.
--
-- In the console the bundle calls main.entry(pluginName, componentName, signalTable, my_handle)
-- and returns its Main, cleanup. Tests pass a deps table to replace sockets, console API,
-- file system, Timer and clock.
local http = require("http")
local mcp = require("mcp")
local server = require("server")
local auth = require("auth")
local settings = require("settings")
local console = require("console")
local log = require("log")
local generic = require("tools.generic")
local bulk = require("tools.bulk")
local show = require("tools.show")
local lua_exec = require("tools.lua_exec")
local deep = require("tools.deep")
local live = require("tools.live")
local guard = require("guard")
local ui = require("ui")

local M = {}
M.VERSION = "0.2.0-alpha.11"
M.PORT = 9800
M.SETTINGS_FILE = "ma3_mcp_settings.json"
M.JOURNAL_FILE = "ma3_mcp_inflight.json"

-- The settings file lives in the console's own gma3_library. GetPath(Library) is not a safe
-- way to find it: when the plugin is imported from a USB stick the console's library path
-- follows the selected drive, and the plugin then wrote a fresh settings file (new PIN) onto
-- the stick; the next restart read the internal file again, with the old PIN (2026-11-05 and
-- 2026-11-06, three times). GetPath(Temp) always points inside the installation
-- (<root>/gma3_<version>/<host>/temp), so the library is derived from it.
function M.library_dir_from_temp(temp)
  if type(temp) ~= "string" then return nil end
  local root, sep = temp:match("^(.-)([/\\])gma3_[^/\\]+[/\\][^/\\]+[/\\]temp[/\\]?$")
  if not root or root == "" then return nil end
  return root .. sep .. "gma3_library"
end

M.INSTRUCTIONS = [[MA3 MCP: this server runs inside a grandMA3 console. Read first, then act.
Start a job with ma3_status, then the bulk reads (ma3_fixtures, ma3_sequences, ma3_pages, ma3_groups, ma3_presets, ma3_macros).
Before deleting or rewriting anything: show the plan, wait for a go, then ma3_backup.
Writes are ma3_command (one command), ma3_commands (a list in one request, preferred for jobs) and ma3_set. A timeout proves nothing: re-read state before resending.
Live state: ma3_playbacks (every sequence running right now, its current cue and executors). When a fixture shows values nobody programmed: ma3_universes (input ports, parked, tester per universe) and ma3_ports (each station's DMX ports). Before a Store, or to see what the operator is working on: ma3_programmer (every user's programmer and selection). Fader levels of the grand, speed, playback and timing masters: ma3_masters. Who the plugin works as: ma3_user. Selected fixtures: ma3_selection. What goes out: ma3_dmx (a universe) and ma3_values (one fixture's attributes before and after the masters).
Deep reads: ma3_cue_timing (fades per cue), ma3_timecode (events), ma3_history (last command, undo list), ma3_export (XML with the values inside cues).
Cue numbers from the bulk tools are console-internal thousandths (1000 = Cue 1); address cues as "Sequence n Cue 1".
Never pass Thru, +, or * on Page/Executor addresses (the console hangs); the tools refuse them.
On a console the plugin only touches objects proven safe there (show data, command history, drives, timecode slots); anything else is refused with [console-guard]: explore it on onPC first. Never run looping or exploratory reads against a console. At most 8 requests a second on a console.
Group commands into ma3_command {undo_group} and close with ma3_undo_close so one Oops reverts the job.]]

M.BIG_ANSWER = 200000   -- an answer over this many bytes is logged with the Lua memory before and after

-- The Lua memory in use, in kB. On a console this is the memory the desk's own screens share.
function M.lua_kb()
  local ok, kb = pcall(collectgarbage, "count")
  return ok and type(kb) == "number" and math.floor(kb) or nil
end

M.COLLECT_AT_KB = 2048   -- garbage the plugin lets pile up before it collects (kB)
M.CEILING_KB = 65536     -- Lua memory above the level at plugin start at which a console runs nothing but ma3_status

local S = { running = false }

-- A console frees the plugin's garbage late. Measured on a grandMA3 light, 2026-12-03, with alpha.10:
-- eight export pages left 16 MB behind (8.5 MB at start, 26.5 MB after); it was still there half a minute
-- later and gone ten minutes later. A run of big reads outruns that, which is how a morning of reads on
-- alpha.9 took the console down. So the plugin cleans up
-- after itself: once an answer has gone out and at least COLLECT_AT_KB has piled up since the last time,
-- it runs a full collection, and notes what that freed and how long it took.
function M.keep_memory(force)
  local ctx = S.ctx
  local kb = ctx and M.lua_kb()
  if not kb then return end
  if not force and kb - (ctx.lua_kb_floor or kb) < M.COLLECT_AT_KB then return end
  local now = S.deps and S.deps.now or os.clock
  local t0 = now()
  pcall(collectgarbage, "collect")
  local after = M.lua_kb() or kb
  local ms = math.floor((now() - t0) * 1000 + 0.5)
  ctx.lua_kb_floor = after
  ctx.collections = (ctx.collections or 0) + 1
  ctx.last_collect = { from_kb = kb, to_kb = after, ms = ms }
  if S.log and (kb - after >= 1024 or ms >= 20) then S.log:add("collected: Lua %d kB > %d kB in %d ms", kb, after, ms) end
  return after
end

-- The seatbelt behind keep_memory: if the memory stands CEILING_KB above its level at plugin start even
-- after a collection, something holds on to it, and a console runs nothing more but ma3_status.
function M.memory_refusal(name)
  local ctx = S.ctx
  if not (ctx and S.console_host) or name == "ma3_status" then return nil end
  local kb = M.lua_kb()
  if not (kb and ctx.lua_kb_start) or kb - ctx.lua_kb_start <= M.CEILING_KB then return nil end
  kb = M.keep_memory(true) or kb
  if kb - ctx.lua_kb_start <= M.CEILING_KB then return nil end
  return string.format("[console-guard] the console's Lua memory is %d MB above its level when the plugin started (%d kB now) and collecting did not bring it down: nothing but ma3_status runs. Stop the plugin and start it again.",
    math.floor((kb - ctx.lua_kb_start) / 1024), kb)
end
function M.state() return S end

local json = require("json")

local io_fs
function M.io_fs() return io_fs() end   -- for tests of the real file access
io_fs = function()
  return {
    read = function(path) local f = io.open(path, "r") if not f then return nil end local d = f:read("a") f:close() return d end,
    write = function(path, data) local f, err = io.open(path, "w") if not f then return nil, err end f:write(data) f:close() return true end,
    append = function(path, data) local f, err = io.open(path, "a") if not f then return nil, err end f:write(data) f:close() return true end,
    -- Nothing below ever holds a whole file in Lua. A console shares its Lua memory with the desk's own
    -- screens; a 7.5 MB export read whole and copied on its way into an answer took the console down
    -- (2026-12-03). Big files are read a range at a time and copied a chunk at a time.
    size = function(path) local f = io.open(path, "rb") if not f then return nil end local n = f:seek("end") f:close() return n end,
    read_range = function(path, offset, n)
      local f = io.open(path, "rb") if not f then return nil end
      f:seek("set", offset) local d = f:read(n) f:close() return d or ""
    end,
    copy = function(src, dst, chunk)
      local a = io.open(src, "rb") if not a then return nil, "could not read " .. tostring(src) end
      local b, err = io.open(dst, "wb") if not b then a:close() return nil, err end
      local total, since = 0, 0
      while true do
        local d = a:read(chunk or 262144)
        if not d then break end
        local okw, errw = b:write(d)
        if not okw then a:close() b:close() return nil, errw end
        total = total + #d
        d = nil
        -- every chunk read is garbage once written: collect every 2 MB, or a 15 MB show file leaves 15 MB behind
        since = since + 1
        if since >= 8 then since = 0; pcall(collectgarbage, "collect") end
      end
      a:close() b:close() return total
    end,
  }
end

-- A log that also appends to a file (rolled when it passes ~256 KB) so a stalled or
-- crashed start can be read back from the console's temp folder.
local function make_log(deps)
  local path = deps.log_path
  local sink
  if path and deps.fs.append then
    sink = function(line)
      local stamp = os.date("%Y-%m-%d %H:%M:%S")
      deps.fs.append(path, stamp .. " " .. line .. "\n")
    end
  end
  return log.new(200, sink)
end

local function real_dns_ips()
  local socket = require("socket")
  local out = {}
  local ok, host = pcall(socket.dns.gethostname)
  if not ok or not host then return out end
  local ok2, info = pcall(socket.dns.getaddrinfo, host)
  if ok2 and type(info) == "table" then
    for _, a in ipairs(info) do if a.family == "inet" and a.addr then out[#out + 1] = a.addr end end
  end
  return out
end

local function pick_bind(deps, c, cfg)
  if cfg.bind then return cfg.bind, "settings" end
  if c:host_type() == "onPC" then return "127.0.0.1", "onPC" end
  -- A console has several network interfaces and the plugin knows none of them by itself: no address
  -- range is built in. Until the operator names the address once (it is kept in the settings file),
  -- the plugin listens on loopback only, and says which addresses this station has.
  local mine = {}
  for _, ip in ipairs(deps.dns_ips()) do
    if not ip:match("^127%.") then mine[#mine + 1] = ip end
  end
  return "127.0.0.1", string.format('no address set, nothing off this station can connect: run Plugin "%s" "bind <ip>" once, then stop and start the plugin%s',
    tostring(S.plugin_name or "MA3 MCP"), #mine > 0 and ("; this station's addresses: " .. table.concat(mine, ", ")) or "")
end

local function error_body(status, reason)
  local msgs = { missing = "missing Authorization: Bearer <PIN>", wrong = "wrong PIN", locked = "too many wrong PINs; try again in a few minutes", origin = "origin not allowed" }
  return status, { ["Content-Type"] = "application/json" },
    json.encode({ jsonrpc = "2.0", error = { code = -32001, message = msgs[reason] or reason } })
end

local function persist()
  if not S.settings then return end
  S.settings.clients = S.auth and S.auth.clients or S.settings.clients
  S.settings.backups = S.ctx and S.ctx.backups or S.settings.backups
  S.settings.pin = S.auth and S.auth.pin or S.settings.pin
  if S.guard then S.settings.quarantine = S.guard.quarantine end
  local ok, err = settings.save(S.deps.fs, S.deps.settings_path, S.settings)
  if not ok then S.log:add("could not save settings: %s", tostring(err)) end
end

-- Pool-button state: if the show has an Appearance named "MA3 MCP", the plugin wears it while
-- running and drops it when stopped. The plugin's name never changes, so Plugin "MA3 MCP"
-- commands keep working. Without that Appearance nothing is sent.
local function show_state_on_button(running)
  if not (S.my_handle and S.c) then return end
  pcall(function()
    if not S.c:object('Appearance "MA3 MCP"') then return end
    local addr = S.my_handle:Parent():ToAddr()
    S.c:cmd(string.format('Set %s Property "Appearance" "%s"', addr, running and "MA3 MCP" or ""))
  end)
end

local function stop(why)
  if S.server then S.server:stop() end
  show_state_on_button(false)
  S.running = false
  persist()
  if S.deps and S.deps.ui then
    if why == "window" then
      if S.deps.ui.refresh then pcall(S.deps.ui.refresh, S) end   -- Main's loop is ending; redraw now
    elseif S.deps.ui.close then
      pcall(S.deps.ui.close)
    end
  end
  if S.log then S.log:add("stopped (%s)", why or "off") end
  if S.c then S.c:echo("MA3 MCP: stopped (%s)", why or "off") end
end

local function start()
  local deps, c = S.deps, S.c
  S.log = S.log or make_log(deps)
  S.log:add("starting v%s", M.VERSION)
  S.settings = settings.load(deps.fs, deps.settings_path)
  if S.settings.generated then
    S.log:add("no readable settings at %s: new PIN generated", deps.settings_path)
    local ok_save, err = settings.save(deps.fs, deps.settings_path, S.settings)
    if not ok_save then S.log:add("could not save settings: %s", tostring(err)) end
  end
  local bind, how = pick_bind(deps, c, S.settings)
  local port = S.settings.port or M.PORT
  local address = bind .. ":" .. port

  S.auth = auth.new({ pin = S.settings.pin, now = deps.now, origin_allowed = "http://" .. address })
  S.auth.clients = S.settings.clients or {}
  -- Console guard (src/guard.lua). Anything that is not onPC is treated as a console.
  S.console_host = c:host_type() ~= "onPC"
  S.settings.quarantine = S.settings.quarantine or {}
  local recovered = guard.recover(deps.fs, deps.journal_path, S.settings.quarantine, os.date("%Y-%m-%d %H:%M"))
  if recovered then
    local what = tostring(recovered.address or recovered.path or recovered.call or "")
    S.log:add("quarantined: the console stopped during %s %s (journal)", recovered.tool, what)
    c:echo("MA3 MCP: the last session stopped during %s %s; it is now refused (Plugin \"%s\" \"quarantine\")",
      recovered.tool, what, tostring(S.plugin_name))
    local ok_q, err_q = settings.save(deps.fs, deps.settings_path, S.settings)
    if not ok_q then S.log:add("could not save settings: %s", tostring(err_q)) end
  end
  S.guard = guard.new({ console = S.console_host, fs = deps.fs, journal_path = deps.journal_path,
    quarantine = S.settings.quarantine, now = deps.now, log = function(fmt, ...) S.log:add(fmt, ...) end })
  c.guard = S.guard
  S.lua_on = (not S.console_host) and S.settings.lua_default ~= false
  S.ctx = {
    budget_ms = 10000, lua_enabled = function() return S.lua_on end, plugin_version = M.VERSION,
    started_at = deps.now(), request_count = 0, last_backup = nil, log = S.log, address = address,
    backups = S.settings.backups or {}, on_backup = function() persist() end, guard = S.guard,
    in_request = false, self_plugin = M.self_plugin(S.plugin_name, S.my_handle),
    lua_kb = M.lua_kb, lua_kb_start = M.lua_kb(), lua_kb_peak = M.lua_kb(), lua_kb_floor = M.lua_kb(), collections = 0,
    memory_refusal = M.memory_refusal,
  }
  local tools = {}
  generic.register(tools, c, S.ctx)
  bulk.register(tools, c, S.ctx)
  show.register(tools, c, S.ctx)
  lua_exec.register(tools, c, S.ctx, deps.globals)
  deep.register(tools, c, S.ctx, deps)
  live.register(tools, c, S.ctx, deps)
  S.tools = tools
  S.dispatcher = mcp.new({ server_name = "MA3 MCP", server_version = M.VERSION, tools = tools, instructions = M.INSTRUCTIONS })

  local handler = function(req, ip)
    local ok, status, reason = S.auth:check(req, ip)
    if not ok then
      S.log:add("refused %s from %s (%s)", req.method .. " " .. tostring(req.path), ip, reason)
      local _, hdrs, body = error_body(status, reason)
      return status, hdrs, body
    end
    if req.path ~= "/mcp" then return 404, { ["Content-Type"] = "text/plain" }, "not found" end
    S.ctx.request_count = S.ctx.request_count + 1
    S.auth:record_client(ip, mcp.client_name(req) or http.header(req, "user-agent"))
    -- While a client request runs, Main refuses arguments that change the plugin's state: a command
    -- that reaches this plugin (Cmd is synchronous) must not switch Lua on or clear the quarantine.
    S.ctx.in_request = true
    local kb_before = M.lua_kb()
    local ok_h, status, hdrs, body = pcall(S.dispatcher.handle, S.dispatcher, req, S.ctx)
    S.ctx.in_request = false
    -- Memory: note what the request left behind and pay the collector for it right away, so garbage from
    -- one answer is not still there when the next one is built. A big answer is logged with the numbers.
    local kb_after = M.lua_kb()
    if kb_after and S.ctx.lua_kb_peak and kb_after > S.ctx.lua_kb_peak then S.ctx.lua_kb_peak = kb_after end
    local size = type(body) == "string" and #body or 0
    if size > M.BIG_ANSWER and kb_before and kb_after then
      S.log:add("big answer: %d bytes, Lua %d kB before, %d kB after", size, kb_before, kb_after)
    end
    S.gc_due = true     -- collected by the server loop once the answer has gone out (it is still in use here)
    if not ok_h then error(status, 0) end
    return status, hdrs, body
  end

  S.server = server.new({ bind = bind, port = port, socket = deps.socket, now = deps.now, handler = handler,
    log = function(fmt, ...) S.log:add(fmt, ...) end })
  local ok, err = S.server:start()
  if not ok then
    S.running = false
    c:echo("MA3 MCP: could not listen on %s: %s", address, tostring(err))
    S.log:add("bind failed on %s: %s", address, tostring(err))
    return false
  end
  S.running = true
  show_state_on_button(true)
  S.log:add("listening on %s (%s)", address, how)
  c:echo("MA3 MCP v%s: listening on %s (%s). PIN: %s", M.VERSION, address, how, S.auth.pin)
  deps.Timer(function()
    while S.running do
      local okS, e = pcall(S.server.step, S.server)
      if not okS then S.log:add("server step error: %s", tostring(e)) end
      if S.gc_due and S.server:idle() then S.gc_due = false; M.keep_memory() end
      coroutine.yield()
    end
  end, 0, 1)
  return true
end

local function status_text()
  local lines = {}
  lines[#lines + 1] = string.format("MA3 MCP v%s: %s", M.VERSION, S.running and ("running on " .. S.ctx.address) or "off")
  if S.auth then lines[#lines + 1] = "PIN: " .. S.auth.pin end
  if S.ctx then lines[#lines + 1] = string.format("requests: %d, Lua: %s, clients: %d", S.ctx.request_count, S.lua_on and "on" or "off", #S.auth.clients) end
  return lines
end

-- This plugin's name (lower case) and pool number, so ma3_command can refuse commands that call it.
function M.self_plugin(name, my_handle)
  local number
  pcall(function() number = tonumber(tostring(my_handle:Parent():ToAddr()):match("(%d+)%s*$")) end)
  return { name = tostring(name or "MA3 MCP"):lower(), number = number }
end

function M.entry(pluginName, componentName, signalTable, my_handle, deps)
  deps = deps or {}
  deps.socket = deps.socket or require("socket")
  deps.fs = deps.fs or io_fs()
  deps.Timer = deps.Timer or Timer
  deps.dns_ips = deps.dns_ips or real_dns_ips
  deps.now = deps.now or deps.socket.gettime
  deps.idle = deps.idle or function() coroutine.yield(0.2) end
  S.deps = deps
  S.plugin_name = pluginName
  S.my_handle = my_handle
  S.signal_table = signalTable
  if deps.ui == nil and not deps.console_api then deps.ui = ui.adapter(_G) end
  -- window actions
  -- Off stops in place; On must come through the console so a new Main session owns the
  -- run (the console calls cleanup when a Main returns, which would stop a server started
  -- from a button handler).
  S.toggle = function()
    if S.running then stop("window") else S.c:cmd_indirect(string.format('Plugin "%s"', tostring(S.plugin_name))) end
  end
  S.regenerate = function() if S.auth then S.auth:regenerate(); persist() end end
  -- The Lua switch is remembered: the window and "lua on"/"lua off" both land here.
  -- On a console the switch holds for this session only: Lua starts off there every time.
  S.set_lua = function(on)
    S.lua_on = on and true or false
    if S.settings and not S.console_host then S.settings.lua_default = S.lua_on; persist() end
  end
  S.next_display = function()
    if not S.settings then return end
    S.settings.display = (S.settings.display or 1) % 4 + 1
    persist()
    if deps.ui and deps.ui.close then deps.ui.close() end
    if deps.ui then pcall(deps.ui.open_or_focus, S) end
  end
  S.c = deps.console_api and console.new(deps.console_api) or console.real()
  if deps.now and not deps.console_api then S.c.now_fn = deps.now end
  local ok_tmp, tmp = pcall(function() return S.c:path("Temp") end)
  if not ok_tmp then tmp = nil end
  if not deps.log_path then
    deps.log_path = (tmp or ".") .. "/ma3_mcp.log"
  end
  S.log = make_log(deps)
  S.log:add("loaded v%s as plugin %q component %q", M.VERSION, tostring(pluginName), tostring(componentName))
  if not deps.settings_path then
    local ok_lib, lib = pcall(function() return S.c:path("Library") end)
    if not ok_lib then lib = nil end
    local internal = M.library_dir_from_temp(tmp)
    local dir = internal or lib or "."
    deps.settings_path = dir .. "/" .. M.SETTINGS_FILE
    -- Migration: a file under GetPath(Library) (the old location, or a stick) is used only
    -- when the internal one does not exist yet, then saved internally.
    if internal and lib and lib ~= internal and not deps.fs.read(deps.settings_path) then
      local old = lib .. "/" .. M.SETTINGS_FILE
      local data = deps.fs.read(old)
      if data then
        deps.fs.write(deps.settings_path, data)
        S.log:add("settings copied from %s", old)
      end
    end
    S.log:add("settings file: %s%s", deps.settings_path, internal and "" or " (library path not derived from temp)")
  end
  if not deps.journal_path then
    deps.journal_path = deps.settings_path:gsub("[^/\\]+$", "") .. M.JOURNAL_FILE
  end

  local function Main(display_handle, argument)
    local arg = tostring(argument or ""):gsub("^%s+", ""):gsub("%s+$", "")
    local lower = arg:lower()
    if lower == "" then
      if S.running then
        -- a second tap while running: just bring the window back
        if deps.ui then pcall(deps.ui.open_or_focus, S, display_handle) end
        return
      end
      if not start() then return end
      if deps.ui then pcall(deps.ui.open_or_focus, S, display_handle) end
      -- The console runs cleanup as soon as Main returns, so Main stays alive for as long
      -- as the server runs. This loop is also where the window gets refreshed.
      S.generation = (S.generation or 0) + 1
      local mine = S.generation
      while S.running and S.generation == mine do
        if deps.ui then pcall(deps.ui.tick, S) end
        deps.idle()
      end
      return
    end
    if S.ctx and S.ctx.in_request and lower ~= "status" and lower ~= "quarantine" then
      S.c:echo('MA3 MCP: "%s" refused during a client request; use the window or the command line at the desk', arg)
      S.log:add("refused argument %q during a client request", arg)
      return
    end
    if lower == "off" or lower == "stop" then stop("off") return end
    if lower == "status" then for _, l in ipairs(status_text()) do S.c:echo(l) end return end
    if lower == "pin" then
      local pin = S.auth and S.auth.pin or settings.load(deps.fs, deps.settings_path).pin
      S.c:echo("MA3 MCP PIN: %s", pin) return
    end
    if lower == "lua on" or lower == "lua off" then
      S.set_lua(lower == "lua on")
      S.c:echo("MA3 MCP: Lua execution %s (kept for the next start)", S.lua_on and "ON" or "off")
      return
    end
    if lower == "quarantine" or lower == "quarantine clear" then
      S.settings = S.settings or settings.load(deps.fs, deps.settings_path)
      local q = (S.guard and S.guard.quarantine) or S.settings.quarantine or {}
      if lower == "quarantine clear" then
        for i = #q, 1, -1 do q[i] = nil end
        S.settings.quarantine = q
        persist()
        if not S.auth then settings.save(deps.fs, deps.settings_path, S.settings) end
        S.c:echo("MA3 MCP: quarantine cleared")
        return
      end
      if #q == 0 then S.c:echo("MA3 MCP: quarantine is empty") return end
      for i, e in ipairs(q) do
        S.c:echo("MA3 MCP quarantine %d: %s %s (%s)", i, tostring(e.tool), tostring(e.address or e.path or e.call or ""), tostring(e.when or "?"))
      end
      return
    end
    if lower == "regen" then
      if not S.auth then S.settings = settings.load(deps.fs, deps.settings_path); S.auth = auth.new({ pin = S.settings.pin, now = deps.now }) end
      local pin = S.auth:regenerate()
      persist()
      S.c:echo("MA3 MCP: new PIN %s", pin) return
    end
    local bind_arg = lower:match("^bind%s+(%S+)$")
    if bind_arg then
      S.settings = S.settings or settings.load(deps.fs, deps.settings_path)
      if bind_arg == "auto" then
        S.settings.bind = nil
      elseif bind_arg:match("^%d+%.%d+%.%d+%.%d+$") then
        S.settings.bind = bind_arg
      else
        S.c:echo('MA3 MCP: bind needs an IPv4 address or "auto", got "%s"', bind_arg) return
      end
      persist()
      S.c:echo("MA3 MCP: bind set to %s (takes effect at the next start)", S.settings.bind or "auto") return
    end
    local port = tonumber(arg)
    if port and port == math.floor(port) and port > 0 and port < 65536 then
      S.settings = S.settings or settings.load(deps.fs, deps.settings_path)
      S.settings.port = math.floor(port)
      persist()
      S.c:echo("MA3 MCP: port set to %d (takes effect at the next start)", port) return
    end
    S.c:echo('MA3 MCP: unknown argument "%s" (use: off, status, pin, lua on, lua off, quarantine, quarantine clear, regen, bind <ip>|auto, <port>)', arg)
  end

  local function cleanup()
    if S.running then stop("cleanup") end
  end

  local function guarded(fn, label)
    return function(...)
      local ok, err = xpcall(fn, debug.traceback, ...)
      if not ok then
        S.log:add("%s failed: %s", label, tostring(err))
        pcall(function() S.c:echo("MA3 MCP: %s failed: %s", label, tostring(err):match("^[^\n]*")) end)
      end
    end
  end

  return guarded(Main, "Main"), guarded(cleanup, "cleanup")
end

return M
