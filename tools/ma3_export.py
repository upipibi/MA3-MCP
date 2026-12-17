#!/usr/bin/env python3
"""Read one object's export from a station a page at a time and write it to a file.

    python3 tools/ma3_export.py "Sequence 22" out.xml            (the console)
    python3 tools/ma3_export.py "Sequence 22" out.xml --onpc     (onPC on this Mac)

The plugin (0.2.0-alpha.10 and later) reads each page straight from the export file, so the station
never holds more than a page, whatever the size of the object. This script asks for the pages one by
one, a pause between them, joins them here on the Mac and strips the embedded <DependencyExport>
blocks here too. It reads the station's Lua memory before, between and after, and stops if the memory
grows by more than --max-growth-mb during the read: on a console that memory is shared with the
desk's own screens.

Why: on 2026-12-03 song exports read whole inside the console took the console down.
Exit 0 with the file written; 1 if the station refused; 2 if stopped for memory or an old plugin.
"""
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))


def strip_dependencies(xml):
    """Remove every <DependencyExport ...>...</DependencyExport> block (and the self-closing form)."""
    out, pos = [], 0
    for m in re.finditer(r"<DependencyExport\b[^>]*?(/>|>)", xml):
        if m.start() < pos:
            continue
        out.append(xml[pos:m.start()])
        if m.group(1) == "/>":
            pos = m.end()
            continue
        depth, scan = 1, m.end()
        for n in re.finditer(r"<(/?)DependencyExport\b[^>]*?(/?)>", xml[scan:]):
            if n.group(2) == "/" and not n.group(1):
                continue
            depth += -1 if n.group(1) else 1
            if depth == 0:
                pos = scan + n.end()
                break
        else:
            pos = len(xml)
    out.append(xml[pos:])
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("address"); ap.add_argument("out")
    ap.add_argument("--onpc", action="store_true")
    ap.add_argument("--pause", type=float, default=0.5, help="seconds between pages")
    ap.add_argument("--max-growth-mb", type=float, default=40.0)
    ap.add_argument("--keep-dependencies", action="store_true")
    args = ap.parse_args()
    caller = os.path.join(HERE, "onpc_call.py" if args.onpc else "mcp_call.py")

    def call(tool, a):
        r = subprocess.run([sys.executable, caller, tool, json.dumps(a)], capture_output=True, text=True, timeout=300)
        if r.returncode in (2, 3):
            sys.exit(f"{tool}: {r.stderr.strip()[-400:]}")
        try:
            return r.returncode == 0, json.loads(r.stdout)
        except ValueError:
            return False, r.stdout.strip()[:400]

    ok, st = call("ma3_status", {})
    if not ok or "lua_kb" not in st:
        print(f"this station's plugin ({st.get('plugin_version') if isinstance(st, dict) else st}) does not report its Lua memory: "
              "it is older than 0.2.0-alpha.10 and reads exports whole. Not exporting.", file=sys.stderr)
        return 2
    start_kb = st["lua_kb"]
    pieces, offset, pages, peak = [], 0, 0, start_kb
    while offset is not None:
        ok, d = call("ma3_export", {"address": args.address, "offset": offset})
        if not ok:
            print(f"refused at offset {offset}: {d}", file=sys.stderr)
            return 1
        pieces.append(d["xml"]); pages += 1
        offset = d.get("next_offset")
        time.sleep(args.pause)
        if pages % 4 == 0 or offset is None:
            _, st = call("ma3_status", {})
            now = st.get("lua_kb", start_kb); peak = max(peak, now)
            if (now - start_kb) / 1024 > args.max_growth_mb:
                print(f"stopped after {pages} pages: the station's Lua memory grew {(now - start_kb) / 1024:.0f} MB "
                      f"({start_kb} to {now} kB). Nothing more was asked.", file=sys.stderr)
                return 2
    xml = "".join(pieces)
    raw = len(xml.encode())
    if not args.keep_dependencies and not d.get("stripped"):
        xml = strip_dependencies(xml)
    with open(args.out, "w") as f:
        f.write(xml)
    print(json.dumps({"address": d.get("address"), "name": d.get("name"), "pages": pages, "raw_bytes": d.get("raw_bytes", raw),
                      "bytes": len(xml.encode()), "lua_kb_start": start_kb, "lua_kb_end": st.get("lua_kb"), "lua_kb_peak": peak, "out": args.out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
