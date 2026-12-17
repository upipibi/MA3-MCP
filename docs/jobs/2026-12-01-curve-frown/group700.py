"""Group 700 `Ladder LEDs` as a map of the platform (2026-12-01, proposal).

Aaron, on the curve: "the base isnt at the front of the curve in the all leds group", then chose
"Fix group 700": rebuild its selection grid as a map (curve on top, base in front, ladder 14 added),
so MAtricks and phasers run across the real shape. Until now 700 held 650 LEDs, one ladder per grid
row, with no shape and without ladder 14.

The map follows Layout 1 as drawn today (his place groups 701-710 gave that shape), with one change he
asked for: the curve sits behind the base (top of the grid), the base in front of it (below).
- Scale: one grid column = half a layout cell, so the 89-wide platform top spans about the same 178
  columns as the 180 curve LEDs. Base LEDs land on even columns.
- Curve: LED k of group 709's order (ladder 14, 9, 10) at x = k, as a frown: middle at y 0, ends at
  y CURVE_H.
- Base: every other ladder LED at its Layout 1 position: the two top lines, the six 5 x 10 legs, and
  the parked ladder 11 and skipped LEDs, starting GAP rows under the curve's ends.

usage: group700.py plan <groups.json> <fixtures.json> <layout.xml> <plan.json> [preview.png]"""
import json, sys
import xml.etree.ElementTree as ET

CURVE_H, GAP = 12, 2
LEFT, TOPY, CELL = -940, -395, 9          # layout x of the platform's left edge, y of the rear top line, cell size

def s16(v):
    v = int(v or 0); return v - 65536 if v > 32767 else v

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
    curve = [int(a["id"]) for a in sorted((a for a in G["Curve"]["member_details"] if int(a["id"]) not in top), key=lambda a: a["x"])]
    n = len(curve); assert n == 180
    pts = {}
    for k, fid in enumerate(curve):
        t = (k - (n - 1) / 2) / ((n - 1) / 2)
        pts[fid] = (k, round(CURVE_H * t * t), "curve")
    els = list(next(ET.fromstring(xml).iter("Layout")).iter("Element"))
    y0 = CURVE_H + GAP
    for e in els:
        f = e.get("FixtureID")
        if not (f and f.isdigit()) or int(f) not in lad or int(f) in pts: continue
        x, y = s16(e.get("PosX")), s16(e.get("PosY"))
        pts[int(f)] = (round((x - LEFT) / CELL) * 2, y0 + round((TOPY - y) / CELL), "base")
    missing = set(lad) - set(pts); assert not missing, len(missing)
    cells = {}
    for f, (x, y, _) in pts.items(): cells.setdefault((x, y), []).append(f)
    clash = {k: v for k, v in cells.items() if len(v) > 1}
    xs = [p[0] for p in pts.values()]; ys = [p[1] for p in pts.values()]
    shift = -min(xs)
    rows = [{"fid": f, "ladder": lad[f][0], "led": lad[f][1], "x": x + shift, "y": y, "part": part} for f, (x, y, part) in pts.items()]
    return {"count": len(rows), "grid": [max(xs) - min(xs) + 1, max(ys) + 1], "clashes": len(clash), "members": sorted(rows, key=lambda r: (r["y"], r["x"]))}

if __name__ == "__main__" and sys.argv[1] == "plan":
    p = plan(json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), open(sys.argv[4]).read())
    json.dump(p, open(sys.argv[5], "w"), indent=0)
    print(p["count"], "LEDs | grid", p["grid"], "| cells holding two LEDs:", p["clashes"])
    if len(sys.argv) > 6:
        from PIL import Image, ImageDraw
        W, H = p["grid"]; sc = 8
        im = Image.new("RGB", (W * sc + 20, H * sc + 20), (20, 20, 24)); d = ImageDraw.Draw(im)
        col = {"Ladder 14": (255, 80, 80), "Ladder 9": (120, 220, 255), "Ladder 10": (80, 160, 255)}
        for r in p["members"]:
            a, b = 10 + r["x"] * sc, 10 + r["y"] * sc
            d.rectangle([a, b, a + sc - 2, b + sc - 2], fill=col.get(r["ladder"], (120, 230, 120)))
        im.save(sys.argv[6])

if __name__ == "__main__" and sys.argv[1] == "run":
    # Built 2026-12-01 on Aaron's "go ahead with group 700". Through onPC as the MCP user: its selection, not his.
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    s = json.load(open(os.path.expanduser("~/MALightingTechnology/gma3_library/ma3_mcp_settings.json")))
    os.environ["MA3_MCP_URL"] = "http://127.0.0.1:%s/mcp" % s.get("port", 9800); os.environ["MA3_MCP_PIN"] = str(s.get("pin", ""))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); U = "group-700-map"
    ok, g = call("ma3_groups", {"offset": 699, "limit": 1}); g = g["rows"][0]
    if g["name"].strip() != "Ladder LEDs" or g["member_count"] != 650: sys.exit(f"group 700 changed since the plan: {g['name']} {g['member_count']}: re-plan")
    order = sorted(p["members"], key=lambda r: (r["y"], r["x"]))
    cmds = ["ClearSelection", "Reset Selection 1 MAtricks"]
    for r in order: cmds += [f"Grid {r['x']}/{r['y']}", f"Fixture {r['fid']}"]
    cmds += ['Store Group 700 "Ladder LEDs" /Overwrite', "ClearSelection"]
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": U, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: print("STOPPED:", bad[:3], f"(undo group {U} may be open)"); sys.exit(1)
    ok, g = call("ma3_groups", {"offset": 699, "limit": 1}); g = g["rows"][0]
    want = {r["fid"]: (r["x"], r["y"]) for r in p["members"]}
    got = {int(a["id"]): (a["x"], a["y"]) for a in g["member_details"]}
    wrong = [f for f in want if got.get(f) != want[f]]
    print(f"{len(cmds)} commands in undo group {U}; group 700 '{g['name']}' holds {g['member_count']}; wrong or missing positions: {len(wrong)} {wrong[:5]}; extra: {len(set(got) - set(want))}")
    json.dump(g, open("groups-700-after.json", "w"))
