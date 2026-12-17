-- Show-file tools. ma3_backup never renames the current show (SaveShow "<new name>" opens a
-- "change show file name?" dialog that would stall the plugin): it saves the show under its
-- own name through CmdIndirect, waits for the file to be rewritten, then copies the file.
local M = {}

M.STEM_LENGTH = 16
M.KEEP = 5
M.COPY_CHUNK = 262144

local function entry_for(c, name)
  local ok, list = pcall(function() return c:dirlist(c:path("Showfiles"), "*.show") end)
  if not ok or type(list) ~= "table" then return nil end
  for _, it in ipairs(list) do
    if type(it) == "table" and it.name == name .. ".show" then return it end
  end
  return nil
end

local function wait_for_rewrite(c, ctx, name, before_time, before_size)
  local t0 = c:now()
  local budget = (tonumber(ctx.budget_ms) or 10000) / 1000
  while true do
    local e = entry_for(c, name)
    if e and (e.time ~= before_time or e.size ~= before_size) then return e end
    if c:now() - t0 > budget then return nil end
    c:yield()
  end
end

-- A show file is copied a chunk at a time and never read whole: it is 15 MB and more, and on a console
-- the Lua memory is shared with the desk's own screens (2026-12-03).
local function io_fs()
  return {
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

function M.register(tools, c, ctx)
  ctx.backups = ctx.backups or {}
  local fs = ctx.fs or io_fs()

  tools.ma3_backup = {
    description = "Make a backup copy of the current show file: saves the show under its current name (no dialog), waits for the file, then copies it to '<first 16 chars of show name>_mcp_<MMDD_HHMM>.show'. Returns {backup, current, stem}. Never deletes or renames show files; the last five backup names are kept in the plugin window. Call this before any job that deletes or rewrites.",
    inputSchema = { type = "object", properties = {} },
    handler = function()
      local show = c:show_name()
      if not show or show == "" then return nil, "no show name available (is a show loaded?)" end
      if show:find('"', 1, true) then return nil, "the show name contains a quote; rename the show on the console first" end
      local stem = show:sub(1, M.STEM_LENGTH)
      local stamp = ctx.now_date and ctx.now_date() or os.date("%m%d_%H%M")
      local backup = stem .. "_mcp_" .. stamp
      local before = entry_for(c, show) or {}
      local before_time, before_size = before.time, before.size   -- captured before the save
      c:cmd_indirect(string.format('SaveShow "%s"', show))
      local saved = wait_for_rewrite(c, ctx, show, before_time, before_size)
      if not saved then
        return nil, "the show file was not rewritten within the time budget; check the console (a dialog may be open) before retrying"
      end
      local dir = c:path("Showfiles")
      -- copied a chunk at a time: a show file is 15 MB and more, and must never sit in Lua whole
      local bytes, err = fs.copy(dir .. "/" .. show .. ".show", dir .. "/" .. backup .. ".show", M.COPY_CHUNK)
      if not bytes then return nil, "copy failed: " .. tostring(err) end
      table.insert(ctx.backups, 1, backup)
      while #ctx.backups > M.KEEP do table.remove(ctx.backups) end
      ctx.last_backup = backup
      if ctx.on_backup then pcall(ctx.on_backup, backup) end
      return { backup = backup, current = show, stem = stem, bytes = bytes }
    end,
  }

  tools.ma3_save = {
    description = "Save the show under its current name (no dialog). Returns {saved}.",
    inputSchema = { type = "object", properties = {} },
    handler = function()
      local show = c:show_name()
      if not show or show == "" then return nil, "no show name available (is a show loaded?)" end
      c:cmd_indirect(string.format('SaveShow "%s"', show))
      return { saved = show }
    end,
  }
end

return M
