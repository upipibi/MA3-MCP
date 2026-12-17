-- In-memory file system for tests. `largest_read` is the biggest piece of a file handed out in one
-- call: the plugin must never take a whole large file into Lua (the console went down on that).
local M = {}
function M.new()
  local files = {}
  local fs
  local function note(n) if n > fs.largest_read then fs.largest_read = n end end
  fs = {
    files = files, largest_read = 0,
    read = function(path) local d = files[path] if d then note(#d) end return d end,
    write = function(path, data) if files.readonly then return nil, "read-only" end files[path] = data return true end,
    append = function(path, data) if files.readonly then return nil, "read-only" end files[path] = (files[path] or "") .. data return true end,
    size = function(path) local d = files[path] return d and #d or nil end,
    read_range = function(path, offset, n)
      local d = files[path] if not d then return nil end
      local piece = d:sub(offset + 1, offset + n) note(#piece) return piece
    end,
    copy = function(src, dst, chunk)
      if files.readonly then return nil, "read-only" end
      local d = files[src] if not d then return nil, "could not read " .. tostring(src) end
      chunk = chunk or 262144
      local out, i = {}, 1
      while i <= #d do local piece = d:sub(i, i + chunk - 1) note(#piece) out[#out + 1] = piece i = i + chunk end
      files[dst] = table.concat(out) return #d
    end,
  }
  return fs
end
return M
