"""Second pass on the ramp pixels in Layout 1 (2026-12-10). Aaron: "The right half in the layout looks like
two rows instaed of one, and the cornerd when the cuve leds meet the platform is all garbled".

Only the 600 new cells move (elements stay, see ramp.py):
- the curve is one row on both halves, 138 pixels each side of the middle;
- the curve's ends sit higher (cell centres at y -399), so at the landing the curve no longer lies on
  run B's line along the platform's back;
- run A's other 162 pixels are drawn as the steps: six rows of 27 across the ramp's width below its
  house-left end, snaking. A guess from the numbers: 27 pixels at 30 per metre is the ramp's 0.85 m width,
  and six steps make the deck's 0.9 m;
- run B after the curve as before: 41 along the platform's back, 39 down the house-left side, 82 along
  the front.

usage: ramp2.py plan <layout-now.xml> <plan2.json> [preview.png]
       ramp2.py run <plan2.json>"""
import json, math, os, sys
import xml.etree.ElementTree as ET

BOX = (-960, -540, 840, 180); CELL = 10
CX, A_AX = -592.87, 308.84
Y_END, Y_TOP = -399.0, -366.0
N_CURVE = 138
STEPS = {"rows": 6, "per": 27, "x_in": -860.0, "x_out": -945.0, "y0": -411.0, "dy": -10.0}
B_REST = (41, 39, 82)
BACK_Y, LEFT_X, FRONT_Y, RIGHT_X = -410.5, -434.5, -534.5, -139.5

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

def arc(t0, t1, steps=1000):
    return [(CX - A_AX * math.cos(math.pi * (t0 + (t1 - t0) * i / steps)), Y_END + (Y_TOP - Y_END) * math.sin(math.pi * (t0 + (t1 - t0) * i / steps))) for i in range(steps + 1)]

def positions():
    a = even_along(arc(0.5, 0.0), N_CURVE)
    S = STEPS
    for r in range(S["rows"]):
        xs = [S["x_in"] + (S["x_out"] - S["x_in"]) * (c + 0.5) / S["per"] for c in range(S["per"])]
        if r % 2: xs.reverse()
        a += [(x, S["y0"] + S["dy"] * r) for x in xs]
    b = even_along(arc(0.5, 1.0), N_CURVE)
    b += even_along([(CX + A_AX - 8, BACK_Y), (LEFT_X, BACK_Y)], B_REST[0])
    b += even_along([(LEFT_X, BACK_Y), (LEFT_X, FRONT_Y)], B_REST[1])
    b += even_along([(LEFT_X, FRONT_Y), (RIGHT_X, FRONT_Y)], B_REST[2])
    assert len(a) == 300 and len(b) == 300
    out = []
    for cx, cy in a + b:
        out.append((min(max(round(cx - CELL / 2), BOX[0] + 1), BOX[0] + BOX[2] - CELL - 1), min(max(round(cy - CELL / 2), BOX[1] + 1), BOX[1] + BOX[3] - CELL - 1)))
    return out

def hit(a, b): return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

if __name__ == "__main__" and sys.argv[1] == "plan":
    els = list(next(ET.fromstring(open(sys.argv[2]).read()).iter("Layout")).iter("Element"))
    where = {int(e.get("FixtureID")): i for i, e in enumerate(els, 1) if (e.get("FixtureID") or "").isdigit()}
    xy = positions(); cells = []
    for k in range(600):
        fid = 100010 + k; i = where[fid]; e = els[i - 1]
        cells.append({"element": i, "fixture": fid, "x": xy[k][0], "y": xy[k][1], "from": [s16(e.get("PosX")), s16(e.get("PosY"))]})
    json.dump({"count": len(els), "cells": cells}, open(sys.argv[3], "w"), indent=0)
    mine = {c["element"] for c in cells}; rects = [(c["x"], c["y"], CELL, CELL) for c in cells]
    def fnum(e):
        f = e.get("FixtureID") or ""; return f if f.isdigit() else "0"
    others = [(i, s16(e.get("PosX")), s16(e.get("PosY")), int(e.get("Width") or 0), int(e.get("Height") or 0), fnum(e)) for i, e in enumerate(els, 1) if i not in mine]
    under = [o[0] for o in others if o[3] <= 100 and not (20000 <= int(o[5] or 0) <= 20999) and any(hit(o[1:5], r) for r in rects)]
    print(len(cells), "cells |", sum(1 for c in cells if [c["x"], c["y"]] != c["from"]), "move | other (non-ladder) elements under them:", under)
    if len(sys.argv) > 4:
        from PIL import Image, ImageDraw
        x0, x1, y0, y1, sc = -970, -110, -545, -350, 2.0
        im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (20, 20, 24)); d = ImageDraw.Draw(im)
        def rect(x, y, w, h, **kw):
            a, b = (x - x0) * sc, (y1 - y - h) * sc; d.rectangle([a, b, a + w * sc - 1, b + h * sc - 1], **kw)
        rect(*BOX, outline=(150, 120, 60))
        for o in others:
            f = int(o[5] or 0)
            if 20000 <= f <= 20999:
                col = (255, 190, 60) if 20563 <= f <= 20662 else (255, 120, 60) if 20308 <= f <= 20408 else (110, 110, 110) if o[1] < -440 else (90, 170, 90)
                rect(o[1], o[2], o[3], o[4], fill=col)
        pal = [(255, 70, 70), (255, 150, 150), (255, 215, 215), (70, 150, 255), (140, 200, 255), (215, 235, 255)]
        for k, c in enumerate(cells): rect(c["x"], c["y"], CELL, CELL, fill=pal[k // 100])
        for k, c in enumerate(cells):
            if k % 100 == 0: d.text(((c["x"] - x0) * sc - 2, (y1 - c["y"]) * sc + 2), str(35 + k // 100), fill=(255, 255, 255))
        im.save(sys.argv[4])

if __name__ == "__main__" and sys.argv[1] == "run":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); cells = p["cells"]; U = "ramp-pixels-2"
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
    if stale: sys.exit(f"elements changed since the plan: {stale[:5]}: re-plan")
    cmds = [f'Set Layout 1.{c["element"]} Property "PosX" {c["x"]} "PosY" {c["y"]}' for c in cells if [c["x"], c["y"]] != c["from"]]
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": U, "stop_on_error": True, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: sys.exit(f"STOPPED: {bad[:3]} (undo group {U} may be open)")
    got = read()
    wrong = [c["element"] for c in cells if (got[c["element"]]["ID"], sx(got[c["element"]]["POSX"]), sx(got[c["element"]]["POSY"])) != (c["fixture"], c["x"], c["y"])]
    print(f"{len(cmds)} commands in undo group {U}; mismatches after: {len(wrong)} {wrong[:5]}")
