"""Ramp pixels in Layout 1 (2026-12-10): the old curve LEDs out, the six new 100-pixel strings in.

Aaron: "The LEDs on the steps and cuved parts are gone. The pixels we just patched are taking their place.
The first three start center on the curve, and go house right left. The second three also start cetner on
the curve, and go house left to right, up to the platform and across the front, but not around the far house
right corner and back", then "we doint need to unpatch the curved LEDs just, clean up groups and the layout".

Read as two runs of 300 pixels in series (Grp 35 > 36 > 37 and Grp 38 > 39 > 40), both starting at the middle
of the curve:
- run A (FID 100010-100309) from the middle towards house left, down to the stairs;
- run B (FID 100310-100609) from the middle towards house right, onto the platform, along its back edge to
  the house-left side, down that side and along the front to the house-right front corner.

Drawn in the `Ladder LEDs` box on the half-ellipse of 2026-12-01 (`../2026-12-01-curve-frown/platform.py`),
10 x 10 cells that overlap:
- run A on the left quarter, three deep (300 pixels in about 330 units: each shows about 3 units);
- run B: 138 pixels on the right quarter two deep, then 41 along the platform's back, 39 down its
  house-left side, 82 along its front, split by the real lengths in his ramp model (4.8 / 1.4 / 1.4 / 2.9 m);
- the platform block that stays (the two top strings and the six legs) moves up 9 units so run B's front
  line has room below it.
The 180 cells of ladders 9, 10 and 14 are deleted from the layout (the fixtures stay patched).

usage: ramp.py plan <fixtures.json> <layout.xml> <plan.json> [preview.png]
       ramp.py run <plan.json>            (through the console's plugin; layout commands only, no selection)"""
import json, math, os, sys
import xml.etree.ElementTree as ET

BOX = (-960, -540, 840, 180)
CELL = 10
CX, A_AX = -592.87, 308.84                    # ellipse centre x and half-width (platform.py: X(0), 3.07 m)
Y_END, Y_TOP = -419.0, -366.0                 # cell centres: ends of the curve, top of the curve
ROW = 7                                       # distance between rows of a band
GONE = ("Ladder 9", "Ladder 10", "Ladder 14")
STAY_SHIFT = 9                                # the platform block moves up by this
PLAT_X_MIN = -440                             # cells right of this belong to the platform block
B_SPLIT = (138, 41, 39, 82)                   # run B: curve, platform back, house-left side, front
OUT = 9                                       # run B sits this far outside the outer top string
# outer top string as drawn today (cell centres), before the shift: platform.py PLAT + LOOP_CELL / 2
LOOP = {"left": -425.5, "right": -139.5, "bottom": -534.5, "top": -428.5}

def s16(v):
    v = int(v or 0); return v - 65536 if v > 32767 else v

def even_along(points, n, inset=0.5):
    """n positions spaced evenly along a polyline, half a pitch in from each end."""
    seg = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    total = sum(seg); out = []; i = 0; acc = 0.0
    for k in range(n):
        target = total * (k + inset) / n
        while i < len(seg) - 1 and acc + seg[i] < target: acc += seg[i]; i += 1
        t = (target - acc) / seg[i] if seg[i] else 0
        p, q = points[i], points[i + 1]; L = seg[i] or 1
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, (q[0] - p[0]) / L, (q[1] - p[1]) / L))
    return out

def arc(t0, t1, steps=1000):
    return [(CX - A_AX * math.cos(math.pi * (t0 + (t1 - t0) * i / steps)), Y_END + (Y_TOP - Y_END) * math.sin(math.pi * (t0 + (t1 - t0) * i / steps))) for i in range(steps + 1)]

def band(points, n, rows, inward):
    """n cells along a path, `rows` deep: pixel k in column k // rows, row k % rows (row 0 on the path)."""
    cols = even_along(points, math.ceil(n / rows)); out = []
    for k in range(n):
        x, y, dx, dy = cols[k // rows]; r = k % rows
        nx, ny = (-dy, dx) if inward == "left" else (dy, -dx)
        out.append((x + nx * ROW * r, y + ny * ROW * r))
    return out

def build(fixtures, xml):
    lad = {}
    def walk(n):
        for i, k in enumerate(n.get("children") or []):
            if isinstance(k.get("fid"), int): lad[k["fid"]] = (n["name"].strip(), i + 1)
            walk(k)
    for r in fixtures["rows"]: walk(r)
    els = list(next(ET.fromstring(xml).iter("Layout")).iter("Element"))
    el_fid = {}
    for i, e in enumerate(els, 1):
        f = e.get("FixtureID")
        if f and f.isdigit(): el_fid[i] = int(f)
    gone = sorted(i for i, f in el_fid.items() if lad.get(f, ("",))[0] in GONE)
    assert len(gone) == 180, len(gone)
    ranges = []                                                       # contiguous runs, highest first
    for i in gone:
        if ranges and ranges[-1][1] == i - 1: ranges[-1][1] = i
        else: ranges.append([i, i])
    ranges.sort(reverse=True)
    def after(i): return i - sum(1 for g in gone if g < i)             # an element's index once the 180 are deleted
    # the platform block that stays: top strings and legs, drawn inside the platform
    stay = []
    for i, f in sorted(el_fid.items()):
        name = lad.get(f, ("",))[0]
        if name.startswith("Ladder") and name not in GONE and name != "Ladder 11":
            e = els[i - 1]; x, y = s16(e.get("PosX")), s16(e.get("PosY"))
            if x >= PLAT_X_MIN: stay.append({"element": after(i), "fixture": f, "x": x, "from_y": y, "y": y + STAY_SHIFT, "ladder": name})
    # run A: from the middle of the curve to the house-left end, three deep, inward = right of travel
    a_xy = band(arc(0.5, 0.0), 300, 3, "left")
    # run B: from the middle to the house-right end, two deep, inward = left of travel... then the platform
    b_ring = band(arc(0.5, 1.0), B_SPLIT[0], 2, "right")
    L = LOOP; top = L["top"] + STAY_SHIFT + OUT; left = L["left"] - OUT; bottom = max(L["bottom"], BOX[1] + 1 + CELL / 2)
    land = (CX + A_AX - 8, top)
    b_back = [(x, y) for x, y, *_ in even_along([land, (left, top)], B_SPLIT[1])]
    b_side = [(x, y) for x, y, *_ in even_along([(left, top), (left, bottom)], B_SPLIT[2])]
    b_front = [(x, y) for x, y, *_ in even_along([(left, bottom), (L["right"], bottom)], B_SPLIT[3])]
    b_xy = b_ring + b_back + b_side + b_front
    assert len(a_xy) == 300 and len(b_xy) == 300
    count_after_delete = len(els) - 180
    new = []
    for k in range(600):
        fid = 100010 + k; cx, cy = (a_xy[k] if k < 300 else b_xy[k - 300])
        x = min(max(round(cx - CELL / 2), BOX[0] + 1), BOX[0] + BOX[2] - CELL - 1)
        y = min(max(round(cy - CELL / 2), BOX[1] + 1), BOX[1] + BOX[3] - CELL - 1)
        part = "A" if k < 300 else ("B curve" if k - 300 < B_SPLIT[0] else "B back" if k - 300 < sum(B_SPLIT[:2]) else "B side" if k - 300 < sum(B_SPLIT[:3]) else "B front")
        new.append({"element": count_after_delete + 1 + k, "fixture": fid, "x": x, "y": y, "part": part, "string": lad[fid][0], "pixel": lad[fid][1]})
    return {"count_before": len(els), "delete": ranges, "gone_fixtures": {str(i): el_fid[i] for i in gone}, "stay": stay, "new": new}, els, el_fid, lad

def hit(a, b): return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

if __name__ == "__main__" and sys.argv[1] == "plan":
    p, els, el_fid, lad = build(json.load(open(sys.argv[2])), open(sys.argv[3]).read())
    json.dump(p, open(sys.argv[4], "w"), indent=0)
    gone = {int(i) for i in p["gone_fixtures"]}
    stay_el = {}                                                        # old index -> new y
    rects = [(c["x"], c["y"], CELL, CELL) for c in p["new"]] + [(c["x"], c["y"], CELL, CELL) for c in p["stay"]]
    inside = all(BOX[0] <= r[0] and r[0] + r[2] <= BOX[0] + BOX[2] and BOX[1] <= r[1] and r[1] + r[3] <= BOX[1] + BOX[3] for r in rects)
    ladder_fids = {f for f, v in lad.items() if v[0].startswith("Ladder") or v[0].startswith("Grp")}
    others = [(i, s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width") or 0), int(e.get("Height") or 0)) for i, e in enumerate(els, 1) if el_fid.get(i) not in ladder_fids]
    under = [o[0] for o in others if o[3] <= 100 and any(hit(o[1:], r) for r in rects)]
    parts = {}
    for c in p["new"]: parts[c["part"]] = parts.get(c["part"], 0) + 1
    print(f'{p["count_before"]} elements now | delete {p["delete"]} | {len(p["stay"])} platform cells up {STAY_SHIFT} | {len(p["new"])} new cells, elements {p["new"][0]["element"]}..{p["new"][-1]["element"]} | inside the box: {inside} | other elements under them: {under}\n', parts)
    if len(sys.argv) > 5:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, sc = -970, -110, -545, -350, 2.0
        im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (20, 20, 24)); d = ImageDraw.Draw(im)
        def rect(x, y, w, h, **kw):
            a, b = (x - x0) * sc, (y1 - y - h) * sc; d.rectangle([a, b, a + w * sc - 1, b + h * sc - 1], **kw)
        rect(*BOX, outline=(150, 120, 60))
        moved = {c["fixture"]: c for c in p["stay"]}
        for i, e in enumerate(els, 1):                                 # what stays: grey-green
            f = el_fid.get(i)
            if f in ladder_fids and i not in gone:
                c = moved.get(f); x, y = (c["x"], c["y"]) if c else (s16(e.get("PosX")), s16(e.get("PosY")))
                name = lad[f][0]; col = (255, 190, 60) if name in ("Ladder 12", "Ladder13") else (255, 120, 60) if name in ("Ladder 7", "Ladder 8") else (110, 110, 110) if name == "Ladder 11" or x < PLAT_X_MIN else (90, 170, 90)
                rect(x, y, CELL, CELL, fill=col)
        col = {"Grp 35": (255, 70, 70), "Grp 36": (255, 150, 150), "Grp 37": (255, 215, 215), "Grp 38": (70, 150, 255), "Grp 39": (140, 200, 255), "Grp 40": (215, 235, 255)}
        for c in p["new"]: rect(c["x"], c["y"], CELL, CELL, fill=col[c["string"]])
        for c in p["new"]:
            if c["pixel"] == 1: d.text(((c["x"] - x0) * sc - 4, (y1 - c["y"]) * sc + 2), c["string"][-2:], fill=(255, 255, 255))
        im.save(sys.argv[5])

if __name__ == "__main__" and sys.argv[1] == "run":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); U = "ramp-pixels"
    def read(lo, hi):
        out = {}; off = lo - 1
        while off < hi:
            ok, r = call("ma3_children", {"address": "Layout 1", "offset": off, "limit": min(200, hi - off), "fields": ["ID", "POSX", "POSY", "WIDTH", "HEIGHT"]}); assert ok, r
            for c in r["children"]: out[c["index"]] = c["properties"]
            off += 200
        return out
    def send(cmds, close=False):
        for i in range(0, len(cmds), 200):
            last = close and i + 200 >= len(cmds)
            ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": U, "stop_on_error": True, **({"close_undo": True} if last else {})})
            bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
            if bad or not ok or r["sent"] != r["total"]: sys.exit(f"STOPPED: {bad[:3]} (undo group {U} may be open)")
    ok, o = call("ma3_object", {"address": "Layout 1"}); assert ok, o
    if o["child_count"] != p["count_before"]: sys.exit(f"layout has {o['child_count']} elements, plan expects {p['count_before']}: re-plan")
    lo = min(int(i) for i in p["gone_fixtures"]); got = read(lo, p["count_before"])
    stale = [i for i, f in p["gone_fixtures"].items() if got[int(i)]["ID"] != f]
    if stale: sys.exit(f"elements changed since the plan: {stale[:5]}: re-plan")
    send([f"Delete Layout 1.{a} Thru {b} /NC" for a, b in p["delete"]])
    ok, o = call("ma3_object", {"address": "Layout 1"}); n0 = p["count_before"] - 180
    if o["child_count"] != n0: sys.exit(f"after the deletes the layout has {o['child_count']} elements, expected {n0}")
    send([f"Assign Fixture {100010 + 100 * s} Thru {100109 + 100 * s} At Layout 1" for s in range(6)])
    new = p["new"]; a, b = new[0]["element"], new[-1]["element"]
    got = read(a, b)
    wrong = [c["element"] for c in new if got.get(c["element"], {}).get("ID") != c["fixture"]]
    if wrong: sys.exit(f"new elements are not where expected: {wrong[:5]} (undo group {U} open)")
    cmds = [f'Set Layout 1.{a} Thru {b} Property "Width" {CELL} "Height" {CELL} "VisibilityBar" "Hidden" "VisibilityObjectName" "Hidden"']
    cmds += [f'Set Layout 1.{c["element"]} Property "PosX" {c["x"]} "PosY" {c["y"]}' for c in new]
    cmds += [f'Set Layout 1.{c["element"]} Property "PosY" {c["y"]}' for c in p["stay"]]
    send(cmds, close=True)
    def sx(v): return v - 65536 if v > 32767 else v
    got = read(min(c["element"] for c in p["stay"]), b)
    bad = [c["element"] for c in new if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"]), got[c["element"]]["WIDTH"], got[c["element"]]["HEIGHT"]) != (c["fixture"], c["x"], c["y"], CELL, CELL)]
    bad += [c["element"] for c in p["stay"] if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["x"], c["y"])]
    print(f"{2 + 6 + len(cmds)} commands in undo group {U}; mismatches after: {len(bad)} {bad[:5]}")
