"""Ladder LEDs box in Layout 1 redrawn as a squeezed plan of the real ramp and platform (2026-12-01).

Aaron: "the left front and rear, center front and rear, and right front and rear, are all pixles on the
platform legs, and the platform as you know is all on the right side. Look at the curve stage model with
the platform top house right, and then you'll see how the layout for the legs doesnt match the real world".
Then, asked: squeeze it into the box (not a layout of its own); LED 1 of each leg is at the bottom; left and
right are house directions; Center Left is the center front leg, Center Right the center rear; "The curve
group just runs in one line, from the base with the stairs all the way up and around the top platform".

Source of the shape: `Christmas Curved Ramp (meters, per part).glb` (his Capture models folder). Plan view,
audience at +z: the ramp is a half-ring, outer radius 3.5 m, inner 2.65 m, centre x 0, from the stairs at
house left (x -3.5, deck 0.9 m high) round the back (z -3.5) to house right (x 2.7..3.45, deck 2.44 m),
where it lands in the back edge of the platform top (x 1.63..4.54, z -0.77..0.61, 2.44 m high, legs
2.36 m). The model has four platform legs; the rig has six strings, front and rear at left, centre, right.

Drawn in the box (x -960..-120, y -540..-360, y up = upstage), x to scale (100.6 px per m), depth squashed:
- the curve (group 709's order: ladder 14, 9, 10; LED 0 at the stairs) as a half-ellipse band two deep,
  7 px cells spaced evenly by arc length, ends at y -430, top at y -364;
- the platform top as two loops around the platform's outline (ladders 13+12 outer, 8+7 inner, both in
  group 709's order), from where the ramp lands towards house left along the back, round the front and up
  the house-right side to its back corner (the back on the house-right side has no LEDs: Aaron);
- the six legs inside the platform as 10 x 5 blocks of 6 px, LED 1 bottom-left, snaking up, front legs
  downstage (lower), rear legs upstage;
- ladder 11 and the 11 LEDs each top line skips (in no place group) parked in the ramp's hollow.

usage: platform.py plan <groups-all.json> <fixtures.json> <layout.xml> <plan.json> [preview.png]
       platform.py run <plan.json> [after.xml]       (through onPC, as the MCP user)"""
import json, math, os, sys
import xml.etree.ElementTree as ET

BOX = (-960, -540, 840, 180)
# Fifth pass (Aaron: "the boxes in the layout for all those are alittle too small that they dont show up on my
# screen"; onPC drew none of the 6-7 unit cells, but does draw the 10 unit Tornado cells). He chose bigger cells
# that overlap over a layout of their own: `--draw 10` keeps every centre and draws each cell 10 x 10.
DRAW = 0
if "--draw" in sys.argv:
    i = sys.argv.index("--draw"); DRAW = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
PXM = 100.6; XOFF = -950 - (-3.55) * PXM          # x_px = XOFF + x_m * PXM
def X(m): return XOFF + m * PXM
RING = {"cx": X(0.0), "a": 3.07 * PXM, "y_end": -418, "top": -364, "cell": 7, "cols": 90}
PLAT = {"x0": round(X(1.63)), "x1": round(X(4.54)), "y0": -538, "y1": -425}
LOOP_CELL, INSET = 7, 9
LEG_CELL, LEG_COLS, LEG_ROWS = 6, 10, 5
LEGS = {"Front Left": ("left", "front"), "Rear Left": ("left", "rear"), "Center Left": ("center", "front"),
        "Center Right": ("center", "rear"), "Right Front": ("right", "front"), "Right Rear": ("right", "rear")}
PARK = {"Ladder 11": (-820, -532, 25), "skipped": (-600, -532, 11)}

def s16(v):
    v = int(v or 0); return v - 65536 if v > 32767 else v

def even_along(points, n):
    """n positions spaced evenly by length along a polyline."""
    seg = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    total = sum(seg); out = []; i = 0; acc = 0.0
    for k in range(n):
        target = total * k / (n - 1) if n > 1 else 0
        while i < len(seg) - 1 and acc + seg[i] < target: acc += seg[i]; i += 1
        t = (target - acc) / seg[i] if seg[i] else 0
        p, q = points[i], points[i + 1]
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, (q[0] - p[0]) / (seg[i] or 1), (q[1] - p[1]) / (seg[i] or 1)))
    return out

def ring_cells(n):
    c = RING["cell"]; b = RING["top"] + c - RING["y_end"]          # vertical half-axis to the outer row's top edge
    a = RING["a"]; cx = RING["cx"]
    pts = [(cx - a * math.cos(math.pi * i / 2000), RING["y_end"] + (b - c) * math.sin(math.pi * i / 2000)) for i in range(2001)]
    centres = even_along(pts, RING["cols"])
    cells = []
    for k in range(n):
        col, row = k // 2, k % 2
        x, y, dx, dy = centres[col]
        nx, ny = -dy, dx                                             # left normal of the direction of travel = outward (up)
        off = 0 if row == 0 else -c                                  # row 1 one cell inward
        cells.append((round(x + nx * off - c / 2), round(y + ny * off - c / 2)))
    return cells

def loop_cells(x0, y0, x1, y1, start_x, n, c):
    """n cells round a rectangle's outline (cell corners), from start_x on the top (back) edge towards house left,
    down the house-left side, along the front, up the house-right side, ending at the house-right back corner.
    Aaron, 2026-12-01: "The platform LEDs dont wrap around the backside on the HR side of the platform, but they
    do on the HL side"."""
    top, bot, L, R = y1 - c, y0, x0, x1 - c
    path = [(start_x, top), (L, top), (L, bot), (R, bot), (R, top)]
    return [(round(x), round(y)) for x, y, *_ in even_along(path, n)]

def build(groups, fixtures, xml):
    G = {g["name"].strip(): g for g in groups["rows"]}
    lad = {}
    def walk(n):
        kids = n.get("children") or []
        if kids and not any(k.get("children") for k in kids) and n["name"].startswith("Ladder"):
            for i, k in enumerate(kids): lad[k["fid"]] = (n["name"], i + 1)
        for k in kids: walk(k)
    for r in fixtures["rows"]: walk(r)
    cells = []
    def put(fid, xy, size, part): cells.append({"fixture": fid, "x": xy[0], "y": xy[1], "w": size, "h": size, "part": part, "ladder": lad[fid][0], "led": lad[fid][1]})
    top_ids = {int(a["id"]) for a in G["Platform Top"]["member_details"]}
    cur = sorted(G["Curve"]["member_details"], key=lambda a: (a["x"], int(a["id"])))
    ring = [int(a["id"]) for a in cur if int(a["id"]) not in top_ids]
    assert len(ring) == 180
    for fid, xy in zip(ring, ring_cells(len(ring))): put(fid, xy, RING["cell"], "Curve")
    ring_end_x = round(RING["cx"] + RING["a"])
    outer = [int(a["id"]) for a in cur if int(a["id"]) in top_ids and lad[int(a["id"])][0] in ("Ladder 12", "Ladder13")]
    inner = [int(a["id"]) for a in cur if int(a["id"]) in top_ids and lad[int(a["id"])][0] in ("Ladder 7", "Ladder 8")]
    assert len(outer) == 89 and len(inner) == 89, (len(outer), len(inner))
    P = PLAT
    for fid, xy in zip(outer, loop_cells(P["x0"], P["y0"], P["x1"], P["y1"], ring_end_x, 89, LOOP_CELL)): put(fid, xy, LOOP_CELL, "Top outer")
    # the inner loop's path is about 70 px shorter: 6 px cells keep its 89 LEDs from overlapping
    for fid, xy in zip(inner, loop_cells(P["x0"] + INSET, P["y0"] + INSET, P["x1"] - INSET, P["y1"] - INSET, ring_end_x, 89, LOOP_CELL - 1)): put(fid, xy, LOOP_CELL - 1, "Top inner")
    ix0, ix1 = P["x0"] + INSET + LOOP_CELL + 2, P["x1"] - INSET - LOOP_CELL - 2
    iy0, iy1 = P["y0"] + INSET + LOOP_CELL + 2, P["y1"] - INSET - LOOP_CELL - 2
    bw, bh = LEG_COLS * LEG_CELL, LEG_ROWS * LEG_CELL
    gap = (ix1 - ix0 - 3 * bw) / 4
    colx = {"left": ix0 + gap, "center": ix0 + 2 * gap + bw, "right": ix0 + 3 * gap + 2 * bw}
    rowy = {"front": iy0 + 1, "rear": iy1 - bh - 1}
    for name, (side, depth) in LEGS.items():
        leds = sorted((int(a["id"]) for a in G[name]["member_details"]), key=lambda f: lad[f][1]); assert len(leds) == 50, name
        for f in leds:
            k = lad[f][1] - 1; r, c = divmod(k, LEG_COLS)
            if r % 2: c = LEG_COLS - 1 - c
            put(f, (round(colx[side] + c * LEG_CELL), round(rowy[depth] + r * LEG_CELL)), LEG_CELL, name)
    placed = {c["fixture"] for c in cells}
    l11 = sorted((f for f in lad if lad[f][0] == "Ladder 11"), key=lambda f: lad[f][1])
    px, py, per = PARK["Ladder 11"]
    for k, f in enumerate(l11):
        r, c = divmod(k, per); put(f, (px + c * 7, py + r * 7), 7, "Ladder 11 (parked)")
    sk = [f for f in lad if f not in placed and f not in set(l11)]
    sk.sort(key=lambda f: (lad[f][0], lad[f][1]))
    px, py, per = PARK["skipped"]
    for k, f in enumerate(sk):
        r, c = divmod(k, per); put(f, (px + c * 7, py + r * 7), 7, "Skipped (parked)")
    assert len({c["fixture"] for c in cells}) == len(cells) == len(lad) == 730, (len(cells), len(lad))
    els = list(next(ET.fromstring(xml).iter("Layout")).iter("Element"))
    where = {}
    for i, e in enumerate(els, 1):
        f = e.get("FixtureID")
        if f and f.isdigit(): where.setdefault(int(f), []).append(i)
    for c in cells:
        el = where.get(c["fixture"], []); assert len(el) == 1, (c["fixture"], el)
        e = els[el[0] - 1]; c["element"] = el[0]
        c["from"] = [s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width")), int(e.get("Height"))]
    if DRAW:                                                           # fifth pass: draw every cell DRAW units, same centre
        for c in cells:
            cx, cy = c["x"] + c["w"] / 2, c["y"] + c["h"] / 2
            c["x"] = min(max(round(cx - DRAW / 2), BOX[0] + 1), BOX[0] + BOX[2] - DRAW - 1)
            c["y"] = min(max(round(cy - DRAW / 2), BOX[1] + 1), BOX[1] + BOX[3] - DRAW - 1)
            c["w"] = c["h"] = DRAW
    cells.sort(key=lambda c: c["element"])
    return {"count_before": len(els), "cells": cells}, els

def hit(a, b): return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

if __name__ == "__main__" and sys.argv[1] == "plan":
    p, els = build(json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), open(sys.argv[4]).read())
    json.dump(p, open(sys.argv[5], "w"), indent=0)
    cs = p["cells"]; rects = [(c["x"], c["y"], c["w"], c["h"]) for c in cs]
    mine = {c["element"] for c in cs}
    inside = all(BOX[0] <= r[0] and r[0] + r[2] <= BOX[0] + BOX[2] and BOX[1] <= r[1] and r[1] + r[3] <= BOX[1] + BOX[3] for r in rects)
    over = sum(1 for i in range(len(rects)) for j in range(i) if hit(rects[i], rects[j]))
    others = [(i, s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width") or 0), int(e.get("Height") or 0)) for i, e in enumerate(els, 1) if i not in mine]
    under = [o[0] for o in others if o[3] <= 100 and any(hit(o[1:], r) for r in rects)]
    parts = {}
    for c in cs: parts[c["part"]] = parts.get(c["part"], 0) + 1
    print(len(cs), "cells | inside the box:", inside, "| overlapping each other:", over, "| other elements under them:", under, "\n", parts)
    if len(sys.argv) > 6:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, sc = -970, -110, -545, -350, 2.0
        im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (20, 20, 24)); d = ImageDraw.Draw(im)
        def rect(x, y, w, h, **kw):
            a, b = (x - x0) * sc, (y1 - y - h) * sc; d.rectangle([a, b, a + w * sc - 1, b + h * sc - 1], **kw)
        rect(*BOX, outline=(150, 120, 60))
        col = {"Curve": {"Ladder 14": (255, 80, 80), "Ladder 9": (120, 220, 255), "Ladder 10": (80, 160, 255)},
               "Top outer": (255, 190, 60), "Top inner": (255, 120, 60), "Ladder 11 (parked)": (150, 150, 150), "Skipped (parked)": (110, 110, 110)}
        for c in cs:
            f = col.get(c["part"], (120, 230, 120)); f = f[c["ladder"]] if isinstance(f, dict) else f
            rect(c["x"], c["y"], c["w"], c["h"], fill=f)
        for name, (side, depth) in LEGS.items():
            m = [c for c in cs if c["part"] == name]; xm = min(c["x"] for c in m); ym = max(c["y"] for c in m)
            d.text(((xm - x0) * sc, (y1 - ym - 14) * sc), f"{side} {depth}", fill=(230, 230, 230))
        im.save(sys.argv[6])

if __name__ == "__main__" and sys.argv[1] == "run":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    s = json.load(open(os.path.expanduser("~/MALightingTechnology/gma3_library/ma3_mcp_settings.json")))
    os.environ["MA3_MCP_URL"] = "http://127.0.0.1:%s/mcp" % s.get("port", 9800); os.environ["MA3_MCP_PIN"] = str(s.get("pin", ""))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); cells = p["cells"]; U = "platform-cells-10" if "platform3" in sys.argv[2] else ("platform-loops" if "platform2" in sys.argv[2] else "platform-plan")
    def sx(v): return v - 65536 if v > 32767 else v
    def read(ids):
        out = {}; lo, hi = min(ids), max(ids); off = lo - 1
        while off < hi:
            ok, r = call("ma3_children", {"address": "Layout 1", "offset": off, "limit": min(200, hi - off), "fields": ["ID", "POSX", "POSY", "WIDTH", "HEIGHT"]}); assert ok, r
            for c in r["children"]: out[c["index"]] = c["properties"]
            off += 200
        return out
    ok, o = call("ma3_object", {"address": "Layout 1"})
    if o["child_count"] != p["count_before"]: sys.exit(f"layout has {o['child_count']} elements, plan expects {p['count_before']}: re-plan")
    got = read([c["element"] for c in cells])
    stale = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["from"][0], c["from"][1])]
    if stale: sys.exit(f"elements changed since the plan: {stale[:5]}: re-plan")
    cmds = []
    for c in cells:
        e = c["element"]
        if [c["x"], c["y"], c["w"], c["h"]] == c["from"]: continue          # already where the plan puts it
        if (c["w"], c["h"]) != tuple(c["from"][2:]): cmds += [f'Set Layout 1.{e} Property "Width" {c["w"]}', f'Set Layout 1.{e} Property "Height" {c["h"]}']
        cmds += [f'Set Layout 1.{e} Property "PosX" {c["x"]}', f'Set Layout 1.{e} Property "PosY" {c["y"]}']
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": U, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: print("STOPPED:", bad[:3], f"(undo group {U} may be open)"); sys.exit(1)
    got = read([c["element"] for c in cells])
    wrong = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"]), got[c["element"]]["WIDTH"], got[c["element"]]["HEIGHT"]) != (c["fixture"], c["x"], c["y"], c["w"], c["h"])]
    print(f"{len(cmds)} commands in undo group {U}; mismatches after: {len(wrong)} {wrong[:5]}")
    if len(sys.argv) > 3:
        ok, r = call("ma3_export", {"address": "Layout 1"}); open(sys.argv[3], "w").write(r["xml"]); print("fresh export saved:", sys.argv[3])
