#!/usr/bin/env python3
"""Calibrate moving lights to a tracking system from a sequence of hand aims.

A light that follows a MArker needs its position and rotation in the patch to be the real ones, in
the tracking system's own frame. This tool works them out from what the operator can give: a
sequence in which every cue aims all the lights at one mark, and where the tracking system says each
mark is. Method, traps and the reasons: .claude/skills/ma3-tracking-calibration/SKILL.md.

    python3 tools/track_cal.py read  <job-dir>        console: export the sequence, read the patch chain
    python3 tools/track_cal.py solve <job-dir> [--loo]  offline: solve, print the report
    python3 tools/track_cal.py write <job-dir> new|old  console, Patch window open: write, read back

<job-dir> holds job.json (written by hand, see the skill) and everything the tool reads and solves.
It is raw show data: keep it under .cache/, never in the repo.

Model (proven on the console 2026-12-10): beam = R . Rz(pan) . Rx(tilt) . (0, 0, -1), with
R = Rz(RotZ) . Rx(RotX) . Ry(RotY); metres, degrees, Z up. A child's position is relative to its
parent in the patch tree. Needs numpy.
"""
import json, math, os, re, subprocess, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE, EDIT = "Root 14.9.7.1.2.", "Root 14.10.7.1.2."   # fixtures by index path: live patch, edit copy
SIG_AIM = 0.4      # degrees: how well a hand aim centres a beam on a mark
SIG_ROT = 2.0      # degrees: how far from level a light hangs (prior on RotX, RotY)
PROPS = ("PosX", "PosY", "PosZ", "RotX", "RotY", "RotZ")


# ---------------------------------------------------------------- geometry
def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]),
            "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def fixture_matrix(r):
    return rot("z", r[2]) @ rot("x", r[0]) @ rot("y", r[1])


def beam(pan, tilt):
    return rot("z", pan) @ rot("x", tilt) @ np.array([0.0, 0.0, -1.0])


def aim_error(pose, point, pan, tilt):
    """Angle in degrees between where the light points and where the point is."""
    a = fixture_matrix(pose[3:6]) @ beam(pan, tilt)
    b = np.asarray(point, float) - pose[:3]; b = b / np.linalg.norm(b)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


def aim_resid(pose, point, pan, tilt):
    a = fixture_matrix(pose[3:6]) @ beam(pan, tilt)
    b = np.asarray(point, float) - pose[:3]; b = b / np.linalg.norm(b)
    r = list(np.degrees(np.cross(a, b)))
    r.append(180.0 if a @ b < 0 else 0.0)     # pointing the wrong way must cost something
    return r


def mark_prior(mark, cam):
    """Where a mark is, from what the tracking system read.

    placed = "circle": the marker's floor circle was laid over the mark in the camera picture. The
    reading is where that sight line meets the floor; the mark is on the same line at its own height.
    placed = "exact": the reading is the mark (a mark on the tracking floor, or the marker's height
    was set to the mark's and its top laid on the mark)."""
    x, y = mark["read"][:2]; h = float(mark.get("height", 0.0))
    if mark.get("placed", "circle") == "circle" and h != 0.0:
        f = (cam[2] - h) / cam[2]
        x, y = cam[0] + (x - cam[0]) * f, cam[1] + (y - cam[1]) * f
    return [x, y, h]


def levenberg(f, v, iters=200, tol=1e-12):
    r = f(v); c = float(r @ r); lam = 1e-2
    for _ in range(iters):
        J = np.zeros((len(r), len(v)))
        for k in range(len(v)):
            u = v.copy(); u[k] += 1e-5; J[:, k] = (f(u) - r) / 1e-5
        A = J.T @ J; g = J.T @ r; done = False
        while True:
            dx = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -g)
            r2 = f(v + dx); c2 = float(r2 @ r2)
            if c2 < c:
                done = abs(c - c2) < tol; v, r, c = v + dx, r2, c2; lam = max(lam / 3, 1e-9); break
            lam *= 4
            if lam > 1e12:
                done = True; break
        if done:
            break
    return v, c


def solve(fids, marks, aims, start, priors, sig_rot=SIG_ROT):
    """Lights and marks together. aims[cue][fid] = (pan, tilt); start[fid] = world pose now;
    priors = [[x, y, z], ...] per mark. Returns ({fid: pose}, [[x, y, z], ...])."""
    P0 = np.array(priors, float)
    sig = [float(m.get("sigma", 0.3)) for m in marks]
    obs = {f: [aims[str(m["cue"])].get(f) for m in marks] for f in fids}

    def one_light(f, pts):
        def cost(x):
            r = []
            for p, o in zip(pts, obs[f]):
                if o: r += aim_resid(x, p, *o)
            return np.array(r + [x[3] * SIG_AIM / sig_rot, x[4] * SIG_AIM / sig_rot])
        s = np.array(start[f], float); best = None
        for turn in (0, 90, 180, 270):        # a hand-nudged patch can be a quarter turn out
            x0 = s.copy(); x0[3] = x0[4] = 0.0; x0[5] += turn
            x, c = levenberg(cost, x0)
            if x[2] > 0 and (best is None or c < best[1] - 1e-9): best = (x, c)
        return best[0]

    v = np.concatenate([one_light(f, P0) for f in fids] + [P0[:, :2].ravel()])
    nl = len(fids) * 6

    def cost(u):
        sp = u[nl:].reshape(-1, 2); r = []
        for i, f in enumerate(fids):
            x = u[i * 6:i * 6 + 6]
            for k, o in enumerate(obs[f]):
                if o: r += aim_resid(x, (sp[k][0], sp[k][1], P0[k][2]), *o)
            r += [x[3] * SIG_AIM / sig_rot, x[4] * SIG_AIM / sig_rot]
        for k in range(len(marks)):
            r += list((sp[k] - P0[k][:2]) * SIG_AIM / sig[k])
        return np.array(r)

    v, _ = levenberg(cost, v, iters=120, tol=1e-10)
    poses = {}
    for i, f in enumerate(fids):
        x = v[i * 6:i * 6 + 6].copy(); x[3:6] = [(a + 180) % 360 - 180 for a in x[3:6]]; poses[f] = x
    sp = v[nl:].reshape(-1, 2)
    return poses, [[float(sp[k][0]), float(sp[k][1]), float(P0[k][2])] for k in range(len(marks))]


# ---------------------------------------------------------------- console
def call(tool, args):
    r = subprocess.run([sys.executable, os.path.join(HERE, "mcp_call.py"), tool, json.dumps(args)],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except ValueError:
        sys.exit("console call failed (%s): %s" % (tool, (r.stdout + r.stderr).strip()[:400]))


def read_obj(root, path):
    d = call("ma3_object", {"address": root + path}); time.sleep(0.3)
    p = d.get("properties")
    if p is None:
        sys.exit("cannot read %s%s: %s" % (root, path, json.dumps(d)[:300]))
    return {"name": p.get("NAME"), "fid": p.get("FID"), "cid": p.get("CID"), "idtype": p.get("IDTYPE"),
            "pos": [p["POSX"], p["POSY"], p["POSZ"]], "rot": [p["ROTX"], p["ROTY"], p["ROTZ"]],
            "dmx_invert_tilt": p.get("DMXINVERTTILT"), "dmx_invert_pan": p.get("DMXINVERTPAN"),
            "offset_pan": p.get("OFFSETPAN"), "offset_tilt": p.get("OFFSETTILT")}


def parents_of(path):
    parts = path.split(".")
    return [".".join(parts[:i]) for i in range(1, len(parts))]


def parse_aims(xml):
    """{cue number: {fid: [pan, tilt]}} from a sequence export; a value a cue does not store tracks."""
    out, last = {}, {}
    for chunk in re.split(r"<Cue ", xml)[1:]:
        m = re.match(r'[^>]*?\bNo="\s*([\d.]+)"', chunk)
        if not m or float(m.group(1)) == 0:
            continue
        for fid, attr, val in re.findall(
                r'<Phaser IDType="0" ID="(\d+)" Attribute="(Pan|Tilt)"[^>]*>\s*<Step [^>]*AbsolutePhys="\*?(-?[\d.]+)"', chunk):
            last.setdefault(fid, {})[attr] = float(val)
        out[str(int(float(m.group(1))))] = {f: [v["Pan"], v["Tilt"]] for f, v in last.items()
                                             if "Pan" in v and "Tilt" in v}
    return out


def cmd_read(job, J):
    xml = os.path.join(job, "export.xml")
    r = subprocess.run([sys.executable, os.path.join(HERE, "ma3_export.py"), "Sequence %d" % J["sequence"], xml],
                       capture_output=True, text=True)
    if r.returncode or not os.path.exists(xml):
        sys.exit("export failed: " + (r.stdout + r.stderr).strip()[-400:])
    aims = parse_aims(open(xml, encoding="utf-8-sig").read())
    json.dump(aims, open(os.path.join(job, "aims.json"), "w"), indent=1)
    print("aims: cues", sorted(aims, key=int), "lights per cue", [len(aims[c]) for c in sorted(aims, key=int)])

    seen, fx = {}, {}
    def chain(path):
        tot = np.zeros(3)
        for pp in parents_of(path):
            if pp not in seen: seen[pp] = read_obj(LIVE, pp)
            if any(abs(a) > 1e-6 for a in seen[pp]["rot"]):
                sys.exit("parent %s (%s) is rotated: this tool only adds parent positions" % (pp, seen[pp]["name"]))
            tot += np.array(seen[pp]["pos"])
        return [float(a) for a in tot]
    for fid, path in J["fixtures"].items():
        o = read_obj(LIVE, path)
        if str(o["fid"]) != str(fid):
            sys.exit("path %s holds FID %s, not %s: fix job.json" % (path, o["fid"], fid))
        o.update(path=path, parent=chain(path)); fx[fid] = o
        note = "  DMX invert tilt" if o["dmx_invert_tilt"] else ""
        if o["offset_pan"] or o["offset_tilt"]: note += "  PAN/TILT OFFSET SET: %s / %s" % (o["offset_pan"], o["offset_tilt"])
        print("light %s  pos %s  rot %s  parents add %s%s" % (fid, np.round(o["pos"], 3).tolist(), np.round(o["rot"], 2).tolist(), np.round(o["parent"], 3).tolist(), note))
    mk = {}
    for name, path in J.get("markers", {}).items():
        o = read_obj(LIVE, path); o.update(path=path, parent=chain(path)); mk[name] = o
        world = np.array(o["pos"]) + np.array(o["parent"])
        flag = "" if np.allclose(world, 0, atol=0.005) else "   <-- NOT ZERO: the console adds this to every tracked position"
        print("marker %s  own %s  parents add %s  total %s%s" % (name, np.round(o["pos"], 3).tolist(), np.round(o["parent"], 3).tolist(), np.round(world, 3).tolist(), flag))
    data = {"fixtures": fx, "markers": mk, "read_at": time.strftime("%Y-%m-%d %H:%M")}
    json.dump(data, open(os.path.join(job, "patch.json"), "w"), indent=1)
    first = os.path.join(job, "patch-original.json")
    if not os.path.exists(first):
        json.dump(data, open(first, "w"), indent=1)


def cmd_solve(job, J, loo):
    aims = json.load(open(os.path.join(job, "aims.json")))
    patch = json.load(open(os.path.join(job, "patch.json")))
    fids = list(J["fixtures"]); marks = J["marks"]; cam = J.get("camera")
    if any(m.get("placed", "circle") == "circle" and m.get("height") for m in marks) and not cam:
        sys.exit("job.json needs \"camera\": [x, y, z] to place marks that are off the tracking floor")
    start = {f: list(np.array(patch["fixtures"][f]["pos"]) + np.array(patch["fixtures"][f]["parent"])) + patch["fixtures"][f]["rot"] for f in fids}
    priors = [mark_prior(m, cam) for m in marks]
    sig_rot = float(J.get("sigma_rot", SIG_ROT))
    poses, spots = solve(fids, marks, aims, start, priors, sig_rot)

    errs = {f: [aim_error(poses[f], spots[k], *aims[str(m["cue"])][f]) if f in aims[str(m["cue"])] else None for k, m in enumerate(marks)] for f in fids}
    flat = [e for f in fids for e in errs[f] if e is not None]
    print("aim rms %.2f deg, worst %.2f deg  (%d lights, %d marks)" % (math.sqrt(np.mean(np.square(flat))), max(flat), len(fids), len(marks)))
    print("\nmark   read from tracking -> used            moved by the lights' aims (m)")
    for k, m in enumerate(marks):
        print("  cue %-3s %s -> %s   %s" % (m["cue"], np.round(priors[k], 2).tolist(), np.round(spots[k], 2).tolist(), np.round(np.array(spots[k][:2]) - np.array(priors[k][:2]), 2).tolist()))
    print("\nlight  position (m)                 rotation (deg)          miss at each mark (in)      moved (ft)")
    out = {}
    for f in fids:
        x = poses[f]
        miss = [None if e is None else math.radians(e) * np.linalg.norm(np.array(spots[k]) - x[:3]) / 0.0254 for k, e in enumerate(errs[f])]
        moved = np.linalg.norm(x[:3] - np.array(start[f][:3])) / 0.3048
        print("  %-5s %-28s %-23s %-27s %.1f" % (f, np.round(x[:3], 3).tolist(), np.round(x[3:6], 2).tolist(), ["-" if a is None else round(float(a), 1) for a in miss], moved))
        out[f] = {"pos": [round(float(a), 3) for a in x[:3]], "rot": [round(float(a), 2) for a in x[3:6]]}
    zs = [poses[f][2] for f in fids]; ys = [poses[f][1] for f in fids]
    print("\nsanity: lights hang at z %.1f to %.1f m, y %.1f to %.1f m%s" % (min(zs), max(zs), min(ys), max(ys), ("; the camera is at %s" % np.round(cam, 1).tolist()) if cam else ""))
    print("        lights on one pipe should come out on one line and one height; a spread of metres means a bad mark or a bad height")
    if loo and len(marks) > 3:
        print("\nleave one mark out (error in deg predicting the mark that was left out):")
        for k, m in enumerate(marks):
            keep = [i for i in range(len(marks)) if i != k]
            p2, _ = solve(fids, [marks[i] for i in keep], aims, start, [priors[i] for i in keep], sig_rot)
            e = [aim_error(p2[f], spots[k], *aims[str(m["cue"])][f]) for f in fids if f in aims[str(m["cue"])]]
            print("  cue %-3s rms %.2f worst %.2f" % (m["cue"], math.sqrt(np.mean(np.square(e))), max(e)))
    json.dump({"lights": out, "marks": spots}, open(os.path.join(job, "solution.json"), "w"), indent=1)


def cmd_write(job, J, which):
    patch = json.load(open(os.path.join(job, "patch-original.json" if which == "old" else "patch.json")))
    sol = json.load(open(os.path.join(job, "solution.json")))["lights"] if which == "new" else None
    want = {}
    for fid, path in J["fixtures"].items():
        o = read_obj(EDIT, path)            # fails while the Patch window is closed: nothing is sent
        if str(o["fid"]) != str(fid):
            sys.exit("edit-copy path %s holds FID %s, not %s: nothing sent" % (path, o["fid"], fid))
        if which == "new":
            par = patch["fixtures"][fid]["parent"]
            want[fid] = [sol[fid]["pos"][i] - par[i] for i in range(3)] + sol[fid]["rot"]
        else:
            want[fid] = patch["fixtures"][fid]["pos"] + patch["fixtures"][fid]["rot"]
    # one property per command and the value in quotes: with several pairs in one command and an
    # unquoted negative value, only the first pair takes and the console still answers OK
    cmds = ['Set %s%s Property "%s" "%.3f"' % (EDIT, J["fixtures"][f], k, v) for f in want for k, v in zip(PROPS, want[f])]
    r = call("ma3_commands", {"commands": cmds, "undo_group": J.get("undo_group", "tracking-calibration"), "stop_on_error": True, "close_undo": True})
    print("sent", r.get("sent"), "of", r.get("total"), "not OK:", [x for x in r.get("results", []) if x.get("result") != "OK"])
    ok = True
    for f in want:
        o = read_obj(EDIT, J["fixtures"][f]); got = o["pos"] + o["rot"]
        d = max(abs(a - b) for a, b in zip(got, want[f])); ok &= d < 0.006
        print(f, "read back", np.round(got, 3).tolist(), "max diff %.4f" % d)
    print("ALL MATCH: now the operator saves the patch" if ok else "MISMATCH: do not save the patch")


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("read", "solve", "write"):
        sys.exit(__doc__)
    job = sys.argv[2]; J = json.load(open(os.path.join(job, "job.json")))
    J["fixtures"] = {str(k): v for k, v in J["fixtures"].items()}
    if sys.argv[1] == "read": cmd_read(job, J)
    elif sys.argv[1] == "solve": cmd_solve(job, J, "--loo" in sys.argv)
    else:
        if len(sys.argv) < 4 or sys.argv[3] not in ("new", "old"): sys.exit("write <job-dir> new|old")
        cmd_write(job, J, sys.argv[3])


if __name__ == "__main__":
    main()
