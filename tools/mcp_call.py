#!/usr/bin/env python3
"""Call one tool on the console's MA3 MCP server, the same JSON-RPC a Claude Code session sends.

Reads the URL and Authorization header of the `ma3` server from ~/.claude.json, so the PIN is never
on a command line or in this repo. For when a session's own connector is stale (after a PIN change).
Set MA3_MCP_URL (e.g. http://127.0.0.1:9800/mcp) and MA3_MCP_PIN to talk to onPC instead.
usage: mcp_call.py <tool> ['<json arguments>']     e.g. mcp_call.py ma3_status
       mcp_call.py --list                          (tool names and input schemas)
Prints the tool's result as JSON. Exit 1 on an error result, 2 on HTTP failure (429 = locked out),
3 when the console hold is set (a 5xx or a broken connection from the console: see HOLD below)."""
import http.client, json, os, sys, urllib.request, urllib.error

def server():
    # MA3_MCP_URL + MA3_MCP_PIN in the environment point at another server (onPC on this Mac) without
    # touching the saved console connector.
    if os.environ.get("MA3_MCP_URL"):
        return os.environ["MA3_MCP_URL"], {"Authorization": "Bearer " + os.environ.get("MA3_MCP_PIN", "")}
    cfg = json.load(open(os.path.expanduser("~/.claude.json")))
    s = cfg["mcpServers"]["ma3"]
    return s["url"], s.get("headers", {})

# The console hold. On 2026-12-03 the console answered HTTP 500 (out of memory) and the reads went on
# until it crashed. Now any 5xx answer, or a connection the console drops in mid-answer, writes this file,
# and every later call to the console stops here until a person removes it. onPC is not held.
HOLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache", "console-hold.json")

def is_console(): return not os.environ.get("MA3_MCP_URL")

def hold(why):
    if not is_console(): return
    os.makedirs(os.path.dirname(HOLD), exist_ok=True)
    import time
    json.dump({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "why": why}, open(HOLD, "w"))

def rpc(method, params, timeout=180):
    if is_console() and os.path.exists(HOLD):
        h = json.load(open(HOLD))
        print(f"CONSOLE HOLD since {h.get('when')}: {h.get('why')}. Nothing is sent to the console. "
              f"Tell Aaron, find the cause, and remove {os.path.normpath(HOLD)} only on his word.", file=sys.stderr); sys.exit(3)
    url, headers = server()
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(url, data=body, headers={**headers, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        text = e.read().decode('utf-8', 'replace')[:300]
        if e.code >= 500: hold(f"HTTP {e.code} on {params.get('name', method)}: {text}")
        print(f"HTTP {e.code}: {text}", file=sys.stderr); sys.exit(2)
    except (ConnectionResetError, http.client.IncompleteRead, http.client.RemoteDisconnected, TimeoutError) as e:
        hold(f"the connection broke during {params.get('name', method)}: {type(e).__name__}")
        print(f"connection broke: {type(e).__name__} {e}", file=sys.stderr); sys.exit(2)

def call(tool, args=None):
    r = rpc("tools/call", {"name": tool, "arguments": args or {}})
    if "error" in r: return False, r["error"]
    res = r["result"]; text = res["content"][0]["text"] if res.get("content") else ""
    try: val = json.loads(text)
    except ValueError: val = text
    return not res.get("isError"), val

if __name__ == "__main__":
    if sys.argv[1] == "--list":
        for t in rpc("tools/list", {})["result"]["tools"]:
            print(t["name"], json.dumps(t.get("inputSchema", {}).get("properties", {})))
        sys.exit(0)
    ok, val = call(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
    print(json.dumps(val, indent=1) if not isinstance(val, str) else val)
    sys.exit(0 if ok else 1)
