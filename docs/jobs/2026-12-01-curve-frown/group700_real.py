"""Group 700 `Ladder LEDs` on the real shape of the ramp and platform (2026-12-01, second version).

The first map (group700.py) copied the old Layout 1 drawing, with the legs spread across the whole
width. Aaron then pointed at his ramp model ("the platform as you know is all on the right side") and
answered: LED 1 of each leg is at the floor; left and right are house directions; Center Left is the
center front leg; the curve group runs in one line from the stairs up and around the platform top.

Grid, 22 cells per metre, house left to house right on X, upstage at the top (Y 0):
- the curve (group 709's order: ladder 14, 9, 10) as a true half circle, radius 3.07 m (the middle of
  the ramp deck), from the stairs end round the back to the platform end, each LED on its own cell;
- the platform top (x 1.63..4.54 m, z -0.77..0.61 m) as two loops round its outline, ladders 13+12 on
  the outer loop, 8+7 on the inner, from where the ramp lands towards house left, round the front and up the
  house-right side to its back corner (no LEDs on the back edge on the house-right side);
- the six legs as straight columns hanging under the platform's front edge at their real x (rear legs
  0.11 m to house left of the front ones, as the platform is turned): LED 50 at the top, LED 1 at the floor;
- ladder 11 and the 22 LEDs the top lines skip, parked in rows under everything.
So a phaser on X sweeps house left to right over ramp, platform and legs together; on Y it runs from the
back of the ramp down to the platform and on down the legs to the floor.

usage: group700_real.py plan <groups-all.json> <fixtures.json> <plan.json> [preview.png]
       group700_real.py run <plan.json>        (through onPC, as the MCP user)"""
import json, math, os, sys

U = 22                                   # grid cells per metre
R = 3.07 * U; CX = 3.6 * U               # ring radius; ring centre x (ring spans 0.5 m .. 6.7 m from the left edge)
TH_END = math.pi - math.asin(0.5 / 3.07)   # the ramp lands on the platform's back edge, about 0.5 m upstage of z 0
def gx(m): return CX + m * U             # metres (model x) -> grid x
def gy(z): return R + z * U              # metres (model z, + = downstage) -> grid y; ring ends at z 0
PLAT = (1.63, 4.54, -0.5, 0.4)          # the model turns the platform about 11 degrees; squared to its average back and front edges
LEG_X = {"left": (1.91, 1.80), "center": (3.14, 3.03), "right": (4.36, 4.25)}   # (front, rear), from the model's legs
LEGS = {"Front Left": ("left", 0), "Rear Left": ("left", 1), "Center Left": ("center", 0),
        "Center Right": ("center", 1), "Right Front": ("right", 0), "Right Rear": ("right", 1)}

def loop(x0, x1, y0, y1, start, n):
    # from the ramp landing towards house left, down the house-left side, along the front, up the house-right
    # side to its back corner: no LEDs on the back edge on the house-right side (Aaron, 2026-12-01)
    path = [(start, y0), (x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; total = sum(seg); out = []
    for k in range(n):
        t = total * k / (n - 1); i = 0
        while i < len(seg) - 1 and t > seg[i]: t -= seg[i]; i += 1
        p, q = path[i], path[i + 1]; f = t / seg[i]
        out.append((round(p[0] + (q[0] - p[0]) * f), round(p[1] + (q[1] - p[1]) * f)))
    return out

def build(groups, fixtures):
    G = {g["name"].strip(): g for g in groups["rows"]}
    lad = {}
    def walk(n):
        kids = n.get("children") or []
        if kids and not any(k.get("children") for k in kids) and n["name"].startswith("Ladder"):
            for i, k in enumerate(kids): lad[k["fid"]] = (n["name"], i + 1)
        for k in kids: walk(k)
    for r in fixtures["rows"]: walk(r)
    pos = {}
    top_ids = {int(a["id"]) for a in G["Platform Top"]["member_details"]}
    cur = sorted(G["Curve"]["member_details"], key=lambda a: (a["x"], int(a["id"])))
    ring = [int(a["id"]) for a in cur if int(a["id"]) not in top_ids]
    for k, f in enumerate(ring):
        th = TH_END * k / (len(ring) - 1)
        pos[f] = (round(CX - R * math.cos(th)), round(R - R * math.sin(th)), "curve")
    start = round(CX - R * math.cos(TH_END))
    x0, x1, z0, z1 = gx(PLAT[0]), gx(PLAT[1]), gy(PLAT[2]), gy(PLAT[3])
    outer = [int(a["id"]) for a in cur if int(a["id"]) in top_ids and lad[int(a["id"])][0] in ("Ladder 12", "Ladder13")]
    inner = [int(a["id"]) for a in cur if int(a["id"]) in top_ids and lad[int(a["id"])][0] in ("Ladder 7", "Ladder 8")]
    for f, xy in zip(outer, loop(round(x0), round(x1), round(z0), round(z1), start, 89)): pos[f] = (*xy, "top outer")
    for f, xy in zip(inner, loop(round(x0) + 2, round(x1) - 2, round(z0) + 2, round(z1) - 2, start, 89)): pos[f] = (*xy, "top inner")
    ytop = round(z1) + 2
    for name, (side, rear) in LEGS.items():
        x = round(gx(LEG_X[side][rear]))
        for a in G[name]["member_details"]:
            f = int(a["id"]); pos[f] = (x, ytop + 50 - lad[f][1], name)      # LED 50 at the top, LED 1 at the floor
    ybot = max(p[1] for p in pos.values()) + 3
    l11 = sorted((f for f in lad if lad[f][0] == "Ladder 11"), key=lambda f: lad[f][1])
    for k, f in enumerate(l11): pos[f] = (k, ybot, "ladder 11 (parked)")
    sk = sorted((f for f in lad if f not in pos), key=lambda f: (lad[f][0], lad[f][1]))
    for k, f in enumerate(sk): pos[f] = (60 + k, ybot, "skipped (parked)")
    assert len(pos) == len(lad) == 730
    minx = min(p[0] for p in pos.values())
    members = [{"fid": f, "x": p[0] - minx, "y": p[1], "part": p[2], "ladder": lad[f][0], "led": lad[f][1]} for f, p in pos.items()]
    cells = {}
    for m in members: cells.setdefault((m["x"], m["y"]), []).append(m["fid"])
    return {"count": len(members), "grid": [max(m["x"] for m in members) + 1, max(m["y"] for m in members) + 1],
            "shared_cells": sum(1 for v in cells.values() if len(v) > 1), "members": members}

if __name__ == "__main__" and sys.argv[1] == "plan":
    p = build(json.load(open(sys.argv[2])), json.load(open(sys.argv[3])))
    json.dump(p, open(sys.argv[4], "w"), indent=0)
    print(p["count"], "LEDs | grid", p["grid"], "| cells holding two LEDs:", p["shared_cells"])
    if len(sys.argv) > 5:
        from PIL import Image, ImageDraw
        W, H = p["grid"]; sc = 6
        im = Image.new("RGB", (W * sc + 20, H * sc + 20), (20, 20, 24)); d = ImageDraw.Draw(im)
        col = {"Ladder 14": (255, 80, 80), "Ladder 9": (120, 220, 255), "Ladder 10": (80, 160, 255)}
        pc = {"top outer": (255, 190, 60), "top inner": (255, 120, 60), "ladder 11 (parked)": (150, 150, 150), "skipped (parked)": (110, 110, 110)}
        for m in p["members"]:
            a, b = 10 + m["x"] * sc, 10 + m["y"] * sc
            c = col.get(m["ladder"]) if m["part"] == "curve" else pc.get(m["part"], (120, 230, 120))
            d.rectangle([a, b, a + sc - 2, b + sc - 2], fill=c)
        im.save(sys.argv[5])

if __name__ == "__main__" and sys.argv[1] == "run":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
    s = json.load(open(os.path.expanduser("~/MALightingTechnology/gma3_library/ma3_mcp_settings.json")))
    os.environ["MA3_MCP_URL"] = "http://127.0.0.1:%s/mcp" % s.get("port", 9800); os.environ["MA3_MCP_PIN"] = str(s.get("pin", ""))
    import mcp_call; call = mcp_call.call
    p = json.load(open(sys.argv[2])); UG = "group-700-real"
    ok, g = call("ma3_groups", {"offset": 699, "limit": 1}); g = g["rows"][0]
    if g["name"].strip() != "Ladder LEDs" or g["member_count"] != 730: sys.exit(f"group 700 changed: {g['name']} {g['member_count']}: re-plan")
    cmds = ["ClearSelection", "Reset Selection 1 MAtricks"]
    for m in sorted(p["members"], key=lambda m: (m["y"], m["x"])): cmds += [f"Grid {m['x']}/{m['y']}", f"Fixture {m['fid']}"]
    cmds += ['Store Group 700 "Ladder LEDs" /Overwrite', "ClearSelection"]
    for i in range(0, len(cmds), 200):
        last = i + 200 >= len(cmds)
        ok, r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": UG, **({"close_undo": True} if last else {})})
        bad = [(x["command"], x["result"]) for x in r.get("results", []) if x["result"] != "OK"] if ok else [r]
        if bad or not ok or r["sent"] != r["total"]: print("STOPPED:", bad[:3], f"(undo group {UG} may be open)"); sys.exit(1)
    ok, g = call("ma3_groups", {"offset": 699, "limit": 1}); g = g["rows"][0]
    want = {m["fid"]: (m["x"], m["y"]) for m in p["members"]}
    got = {int(a["id"]): (a["x"], a["y"]) for a in g["member_details"]}
    wrong = [f for f in want if got.get(f) != want[f]]
    print(f"{len(cmds)} commands in undo group {UG}; group 700 holds {g['member_count']}; wrong or missing: {len(wrong)} {wrong[:5]}; extra: {len(set(got) - set(want))}")
