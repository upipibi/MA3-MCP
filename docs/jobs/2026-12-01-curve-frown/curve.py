"""Redraw the curve in Layout 1 as a frown, with the new ladder 14 in it (2026-12-01).

Aaron: "I updated the curve group with a few more pixles, so the layout need adjusted, the curve in
the layout should be a froun, not a smile in its curve".

Group 709 `Curve` as read today: grid x 0..79 = ladder 14 (80 LEDs, LED 80 at x 0), x 80..129 =
ladder 9, x 130..179 = ladder 10, then x 180..268 = the 178 LEDs of `Platform Top` (two per x). The
platform-top LEDs already have their own two lines in the layout and stay there; this job redraws
the 180 curve LEDs only. Ladder 14 was in the layout already, but as a tangle over the legs.

The arch spans the `Ladder LEDs` box (x -950..-130), ends on the bottom, middle 30 higher, staying
below the legs (their bottom is y -496). 180 LEDs over 820 px leaves about 4.6 px each: cells are
5 x 5 and touch or overlap by one pixel, so the strip reads as one line. Grid x 0 on the left, as
on 2026-11-19.

usage: curve.py plan [--band] <groups.json> <fixtures.json> <layout.xml> <plan.json> [preview.png]
       curve.py run <plan.json> [after.xml]       (through onPC, as the MCP user)"""
import json, os, sys
import xml.etree.ElementTree as ET

X0, X1 = -950, -135          # left edge of the first cell, left edge of the last cell
BASE, RISE, CELL = -536, 30, 5
# Second pass, same evening: "the LED on the curve are too small to be seen on my screen". 180 LEDs in one
# line cannot be bigger than about 4.6 px in this box, so `band` draws them two deep: LED k in column k // 2,
# front row for even k, back row for odd k, 8 px cells. Left-to-right order and the frown stay.
BAND = len(sys.argv) > 1 and "--band" in sys.argv
if BAND:
    sys.argv.remove("--band")
    CELL, RISE, BASE = 8, 21, -537
    X0, X1 = -900, -900 + 8 * 89
LEG_BOTTOM = -496

def s16(v):
    v = int(v or 0); return v - 65536 if v > 32767 else v

def band(k, n):
    col, row = k // 2, k % 2; cols = n // 2
    t = (col - (cols - 1) / 2) / ((cols - 1) / 2)
    return {"x": X0 + CELL * col, "y": round(BASE + RISE * (1 - t * t)) + CELL * row}

def plan(groups, fixtures, xml):
    G = {g["name"].strip(): g for g in groups["rows"]}
    lad = {}
    def walk(n):
        kids = n.get("children") or []
        if kids and not any(k.get("children") for k in kids) and n["name"].startswith("Ladder"):
            for i, k in enumerate(kids): lad[k["fid"]] = (n["name"], i + 1)
        for k in kids: walk(k)
    for r in fixtures["rows"]: walk(r)
    top = {int(a["id"]) for a in G["Platform Top"]["member_details"]}
    cur = sorted((a for a in G["Curve"]["member_details"] if int(a["id"]) not in top), key=lambda a: a["x"])
    xs = [a["x"] for a in cur]
    assert xs == list(range(len(cur))) and len(cur) == 180, (len(cur), xs[:3])
    els = list(next(ET.fromstring(xml).iter("Layout")).iter("Element"))
    where = {}
    for i, e in enumerate(els, 1):
        f = e.get("FixtureID")
        if f and f.isdigit(): where.setdefault(int(f), []).append(i)
    n = len(cur); cells = []
    for k, a in enumerate(cur):
        fid = int(a["id"]); el = where.get(fid, [])
        assert len(el) == 1, (fid, el)
        t = (k - (n - 1) / 2) / ((n - 1) / 2)
        e = els[el[0] - 1]
        cells.append({"element": el[0], "fixture": fid, "ladder": lad[fid][0], "led": lad[fid][1],
                      **(band(k, n) if BAND else {"x": round(X0 + (X1 - X0) * k / (n - 1)), "y": round(BASE + RISE * (1 - t * t))}), "w": CELL, "h": CELL,
                      "from": [s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width")), int(e.get("Height"))]})
    return {"count_before": len(els), "cells": cells}, els

def hit(a, b): return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

if sys.argv[1] == "plan":
    p, els = plan(json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), open(sys.argv[4]).read())
    json.dump(p, open(sys.argv[5], "w"), indent=0)
    mine = {c["element"] for c in p["cells"]}
    others = [(i, s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width") or 0), int(e.get("Height") or 0)) for i, e in enumerate(els, 1) if i not in mine]
    boxes = [o for o in others if o[3] > 100]       # family boxes: the cells must sit inside, not count as hits
    under = [o[0] for o in others if o[3] <= 100 and any(hit(o[1:], (c["x"], c["y"], c["w"], c["h"])) for c in p["cells"])]
    print(len(p["cells"]), "cells | x", p["cells"][0]["x"], "..", p["cells"][-1]["x"] + CELL, "| y", min(c["y"] for c in p["cells"]), "..", max(c["y"] for c in p["cells"]) + CELL,
          "| other elements under the arch:", under, "| top of arch below the legs:", max(c["y"] for c in p["cells"]) + CELL <= LEG_BOTTOM)
    if len(sys.argv) > 6:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, sc = -970, -110, -545, -350, 2.0
        im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (20, 20, 24)); d = ImageDraw.Draw(im)
        def rect(x, y, w, h, **kw):
            a, b = (x - x0) * sc, (y1 - y - h) * sc; d.rectangle([a, b, a + w * sc - 1, b + h * sc - 1], **kw)
        for i, x, y, w, h in others:
            if x + w < x0 or x > x1 or y + h < y0 or y > y1: continue
            if w > 100: rect(x, y, w, h, outline=(90, 90, 110))
            else: rect(x, y, w, h, fill=(120, 230, 120) if els[i - 1].get("FixtureID") else (90, 90, 110))
        col = {"Ladder 14": (255, 80, 80), "Ladder 9": (120, 220, 255), "Ladder 10": (80, 160, 255)}
        for c in p["cells"]: rect(c["x"], c["y"], c["w"], c["h"], fill=col[c["ladder"]])
        im.save(sys.argv[6])
else:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    import mcp_call
    s = json.load(open(os.path.expanduser("~/MALightingTechnology/gma3_library/ma3_mcp_settings.json")))
    os.environ["MA3_MCP_URL"] = "http://127.0.0.1:%s/mcp" % s.get("port", 9800); os.environ["MA3_MCP_PIN"] = str(s.get("pin", ""))
    call = mcp_call.call
    p = json.load(open(sys.argv[2])); cells = p["cells"]; G = "curve-band" if "band" in sys.argv[2] else "curve-frown"
    FIELDS = ["ID", "POSX", "POSY", "WIDTH", "HEIGHT"]   # OBJECT comes back empty for these elements on onPC; ID is the fixture number
    def read(els):
        out = {}
        lo, hi = min(els), max(els); off = lo - 1
        while off < hi:
            ok, r = call("ma3_children", {"address": "Layout 1", "offset": off, "limit": min(200, hi - off), "fields": FIELDS})
            assert ok, r
            for c in r["children"]: out[c["index"]] = c["properties"]
            off += 200
        return out
    def sx(v): return v - 65536 if v > 32767 else v
    ok, o = call("ma3_object", {"address": "Layout 1"})
    if o["child_count"] != p["count_before"]: sys.exit(f"layout has {o['child_count']} elements, plan expects {p['count_before']}: re-plan")
    got = read([c["element"] for c in cells])
    stale = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["from"][0], c["from"][1])]
    if stale: sys.exit(f"elements changed since the plan: {stale[:5]}: re-plan")
    cmds = []
    for c in cells:
        e = c["element"]
        cmds += [f'Set Layout 1.{e} Property "Width" {c["w"]}', f'Set Layout 1.{e} Property "Height" {c["h"]}',
                 f'Set Layout 1.{e} Property "PosX" {c["x"]}', f'Set Layout 1.{e} Property "PosY" {c["y"]}']
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": G, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: print("STOPPED:", bad[:3], f"(undo group {G} may be open)"); sys.exit(1)
    got = read([c["element"] for c in cells])
    wrong = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"]), got[c["element"]]["WIDTH"], got[c["element"]]["HEIGHT"]) != (c["fixture"], c["x"], c["y"], c["w"], c["h"])]
    print(f"{len(cmds)} commands in undo group {G}; mismatches after: {len(wrong)} {wrong[:5]}")
    if len(sys.argv) > 3:
        ok, r = call("ma3_export", {"address": "Layout 1"})
        open(sys.argv[3], "w").write(r["xml"]); print("fresh export saved:", sys.argv[3])
