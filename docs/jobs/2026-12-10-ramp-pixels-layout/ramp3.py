"""Third pass on the ramp pixels in Layout 1 (2026-12-10). Aaron: "its 3 rows, but it didnt look like 3 rows".

So each string is its own row: three parallel rows of 100 pixels on each half of the curve, not one line of
300. Rows are drawn 12 units apart with 10-unit cells, so they show as three lines.

- The curve is an arch left of the platform (x -945 .. -437), no longer over it: the box is too low for
  three rows above the platform's back and three below its front.
- Rows of Grp 35 / 36 / 37 (outer, middle, inner): from the middle of the arch to its house-left side and
  down to the floor line.
- Rows of Grp 38 / 39 / 40: from the middle to the house-right side of the arch, down the platform's
  house-left side and along its front to the house-right front corner. The short piece along the
  platform's back is not drawn (the arch lands on the back house-left corner).
- The platform block that stays (ladders 7, 8, 12, 13 and the legs, 478 cells) moves up another 26
  units (35 from where it was on 2026-12-01) so the three front rows fit under it.
Each row's pixels are spaced evenly along that row.

usage: ramp3.py plan <plan.json> <plan2.json> <layout-after-pass1.xml> <plan3.json> [preview.png]
       ramp3.py run <plan3.json>"""
import json, math, os, sys
import xml.etree.ElementTree as ET

BOX = (-960, -540, 840, 180); CELL = 10; GAP = 12
X_L, X_R = -945.0, -437.5                      # outer row: house-left leg, and the line down the platform's side
Y_TOP, Y_KNEE, Y_FLOOR = -366.0, -466.0, -534.5  # outer row: top of the arch, where it turns straight down, floor line
FRONT0, X_END = -510.5, -139.5                 # row nearest the platform along its front, and where the rows end
SHIFT = 26

def s16(v):
    v = int(v or 0); return v - 65536 if v > 32767 else v

def even_along(points, n):
    seg = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    total = sum(seg); out = []; i = 0; acc = 0.0
    for k in range(n):
        target = total * (k + 0.5) / n
        while i < len(seg) - 1 and acc + seg[i] < target: acc += seg[i]; i += 1
        t = (target - acc) / seg[i] if seg[i] else 0
        p, q = points[i], points[i + 1]
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out

def row_path(side, r, steps=400):
    cx = (X_L + X_R) / 2; a = (X_R - X_L) / 2 - GAP * r; b = (Y_TOP - Y_KNEE) - GAP * r
    sgn = -1 if side == "A" else 1
    pts = [(cx + sgn * a * math.sin(math.pi / 2 * i / steps), Y_KNEE + b * math.cos(math.pi / 2 * i / steps)) for i in range(steps + 1)]
    if side == "A": pts.append((cx - a, Y_FLOOR))
    else: pts += [(cx + a, FRONT0 - GAP * r), (X_END, FRONT0 - GAP * r)]
    return pts

def positions():
    out = []
    for side in "AB":
        for r in range(3): out += even_along(row_path(side, r), 100)
    return [(min(max(round(x - CELL / 2), BOX[0] + 1), BOX[0] + BOX[2] - CELL - 1), min(max(round(y - CELL / 2), BOX[1] + 1), BOX[1] + BOX[3] - CELL - 1)) for x, y in out]

def hit(a, b): return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

if __name__ == "__main__" and sys.argv[1] == "plan":
    p1 = json.load(open(sys.argv[2])); p2 = json.load(open(sys.argv[3]))
    els = list(next(ET.fromstring(open(sys.argv[4]).read()).iter("Layout")).iter("Element"))
    xy = positions(); cells = []
    for k, c in enumerate(p2["cells"]):
        assert c["fixture"] == 100010 + k
        cells.append({"element": c["element"], "fixture": c["fixture"], "x": xy[k][0], "y": xy[k][1], "from": [c["x"], c["y"]]})
    stay = [{"element": c["element"], "fixture": c["fixture"], "x": c["x"], "y": c["y"] + SHIFT, "from": [c["x"], c["y"]]} for c in p1["stay"]]
    json.dump({"count": p2["count"], "cells": cells + stay}, open(sys.argv[5], "w"), indent=0)
    mine = {c["element"] for c in cells + stay}
    rects = [(c["x"], c["y"], CELL, CELL) for c in cells + stay]
    inside = all(BOX[0] <= r[0] and r[0] + r[2] <= BOX[0] + BOX[2] and BOX[1] <= r[1] and r[1] + r[3] <= BOX[1] + BOX[3] for r in rects)
    others = [(i, s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width") or 0), int(e.get("Height") or 0)) for i, e in enumerate(els, 1) if i not in mine]
    under = [o[0] for o in others if o[3] <= 100 and any(hit(o[1:], r) for r in rects)]
    new_r = rects[:600]; stay_r = rects[600:]
    clash = sum(1 for a in new_r for b in stay_r if hit(a, b))
    print(f"{len(cells)} new cells, {len(stay)} platform cells up {SHIFT} | inside the box: {inside} | other elements under them: {under} | new cells touching platform cells: {clash}")
    if len(sys.argv) > 6:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, sc = -970, -110, -545, -350, 2.0
        im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (20, 20, 24)); d = ImageDraw.Draw(im)
        def rect(x, y, w, h, **kw):
            a, b = (x - x0) * sc, (y1 - y - h) * sc; d.rectangle([a, b, a + w * sc - 1, b + h * sc - 1], **kw)
        rect(*BOX, outline=(150, 120, 60))
        for o in others:
            if o[3] <= 12 and BOX[0] <= o[1] <= BOX[0] + BOX[2] and BOX[1] <= o[2] <= BOX[1] + BOX[3]: rect(o[1], o[2], o[3], o[4], fill=(110, 110, 110))
        for c in stay:
            f = c["fixture"]; rect(c["x"], c["y"], CELL, CELL, fill=(255, 190, 60) if 20563 <= f <= 20663 else (255, 120, 60) if 20308 <= f <= 20408 else (90, 170, 90))
        pal = [(255, 70, 70), (255, 160, 60), (255, 230, 90), (70, 150, 255), (90, 220, 220), (200, 130, 255)]
        for k, c in enumerate(cells): rect(c["x"], c["y"], CELL, CELL, fill=pal[k // 100])
        for k, c in enumerate(cells):
            if k % 100 == 0: d.text(((c["x"] - x0) * sc + (-22 if k < 300 else 24), (y1 - c["y"]) * sc - 22), str(35 + k // 100), fill=pal[k // 100])
        im.save(sys.argv[6])

if __name__ == "__main__" and sys.argv[1] == "run":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); cells = p["cells"]; U = "ramp-pixels-3"
    def sx(v): return v - 65536 if v > 32767 else v
    def read():
        out = {}; lo, hi = min(c["element"] for c in cells), max(c["element"] for c in cells); off = lo - 1
        while off < hi:
            ok, r = call("ma3_children", {"address": "Layout 1", "offset": off, "limit": min(200, hi - off), "fields": ["ID", "POSX", "POSY"]}); assert ok, r
            for c in r["children"]: out[c["index"]] = c["properties"]
            off += 200
        return out
    ok, o = call("ma3_object", {"address": "Layout 1"}); assert ok, o
    if o["child_count"] != p["count"]: sys.exit(f"layout has {o['child_count']} elements, plan expects {p['count']}: re-plan")
    got = read()
    stale = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["from"][0], c["from"][1])]
    if stale: sys.exit(f"elements changed since the plan: {len(stale)} {stale[:5]}: re-plan")
    cmds = []
    for c in cells:
        if [c["x"], c["y"]] == c["from"]: continue
        cmds.append(f'Set Layout 1.{c["element"]} Property "PosY" {c["y"]}' if c["x"] == c["from"][0] else f'Set Layout 1.{c["element"]} Property "PosX" {c["x"]} "PosY" {c["y"]}')
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": U, "stop_on_error": True, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: sys.exit(f"STOPPED: {bad[:3]} (undo group {U} may be open)")
    got = read()
    wrong = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["x"], c["y"])]
    print(f"{len(cmds)} commands in undo group {U}; mismatches after: {len(wrong)} {wrong[:5]}")
