#!/usr/bin/env python3
"""What changed in a song between two exports: the cue list, the timing, what each cue stores and
what each cue looks like with tracking applied. Written to learn from Aaron's edits of cues the MCP
programmed: export the sequence before and after, then read the difference.

usage: song_diff.py <before.xml> <after.xml> <fixtures.json> [--json out.json] [--all]
Both files are ma3_export of one sequence. Cues are matched by cue number. `--all` lists every
changed value group, not only the six largest per cue."""
import sys, json, re, collections, colorsys, pathlib
import xml.etree.ElementTree as ET

SKIP_CUES = ("OffCue", "CueZero")
CUE_KEYS = ("Name", "TrigType", "TrigTime", "Release", "Assert", "Cmd", "CmdDelay", "Loop", "Note")
PART_SKIP = ("Guid", "Name")
GROUP = {"Dimmer": "dimmer", "ColorRGB_R": "colour", "ColorRGB_G": "colour", "ColorRGB_B": "colour", "ColorRGB_W": "colour",
         "ColorRGB_GY": "colour", "Color1": "colour", "COLORMIXER": "colour", "Pan": "position", "Tilt": "position",
         "PanTiltDistance": "position", "Zoom": "zoom", "Focus1": "zoom", "Shutter1": "strobe", "Gobo1": "gobo", "Gobo1Pos": "gobo"}


def families(path):
    fam = {}
    def walk(r, parent, depth):
        t = r.get("fixture_type") or parent or "?"
        part = "" if r.get("fixture_type") or depth == 0 else " / " + re.sub(r"[\[\]\d]", "", r.get("name") or "part").strip()
        for key in ("id", "fid"):
            if r.get(key) is not None: fam[str(r[key])] = t + part
        for ch in r.get("children") or []: walk(ch, t, depth + (1 if r.get("fixture_type") else 0))
    for r in json.load(open(path))["rows"]: walk(r, None, 0)
    def family(fid):
        f = fam.get(fid)
        if f is None:
            top = fam.get(fid.split(".")[0])
            f = (top.split(" / ")[0] + " / part") if top and "." in fid else (top or "id " + fid.split(".")[0])
        return f.replace("### ", "")
    return family


def num(v):
    try: return round(float(str(v).lstrip("*")), 2)
    except (TypeError, ValueError): return None


def preset(p):
    if not p: return None
    p = p.replace("&apos;", "'").replace("'", "")
    return p.split(".", 1)[1] if "." in p else p


def value(ph, embedded=None):
    """One stored value as a comparable tuple: (preset, relative preset, step values, relative values, speed,
    speed master, phase, steps). A value that follows a preset carries no numbers here (the preset decides
    them); the numbers the export embeds go to `embedded`, so an edit of the preset itself can be told apart."""
    steps = ph.findall("Step")
    raw = [s.get("Absolute") if s.get("Absolute") is not None else s.get("AbsolutePhys") for s in steps]
    if any((r or "").startswith("Specials:Release") for r in raw): return ("release",)
    vals = tuple(x for x in (num(r) for r in raw) if x is not None)
    rels = tuple(x for x in (num(s.get("Relative")) for s in steps) if x is not None)
    p = preset(ph.get("AbsPreset"))
    if p and embedded is not None: embedded[(p, ph.get("ID", "?"), ph.get("Attribute", "?"))] = vals
    return (p, preset(ph.get("RelPreset")), () if p else vals, rels, num(ph.get("Speed")), ph.get("SpeedMaster"), num(ph.get("Phase")), len(steps))


def label(v):
    if v is None: return "nothing"
    if v == ("release",): return "release"
    p, rp, vals, rels, speed, master, phase, steps = v
    out = ("preset " + p) if p else ("-".join("%g" % x for x in vals) if vals else "?")
    if steps > 1 or rp or rels:
        bpm = (" %g bpm" % round(speed / SPEED_UNIT, 1)) if speed else ""
        out = "phaser %d steps %s%s%s%s" % (steps, out, (" rel " + rp) if rp else "", bpm, (" on " + master) if master and master != "None" else "")
    return out


SPEED_UNIT = 2 ** 24 / 60     # the export writes a phaser speed as Hz x 2^24; shown as beats a minute


def colour(state, fid):
    rgb = [state.get((fid, "ColorRGB_" + c)) for c in "RGB"]
    if not all(rgb) or any(x == ("release",) or not x[2] for x in rgb):
        p = next((x[0] for x in rgb if x and x != ("release",) and x[0]), None)
        return ("preset " + p) if p else None
    w = state.get((fid, "ColorRGB_W")); wv = w[2][0] if w and w != ("release",) and w[2] else 0
    r, g, b = (x[2][0] for x in rgb)
    moving = any(x[7] > 1 for x in rgb)
    return "%s (%d %d %d%s)%s" % (colour_name(r, g, b, wv), round(r), round(g), round(b), " w%d" % round(wv) if wv else "", " phaser" if moving else "")


def colour_name(r, g, b, w=0):
    if max(r, g, b, w) < 3: return "off"
    if w > 60 and max(r, g, b) < 40: return "white"
    h, s, v = colorsys.rgb_to_hsv(r / 100, g / 100, b / 100)
    if s < 0.18: return "white" if w > 20 or v > 0.5 else "dim white"
    h *= 360
    for lim, n in ((15, "red"), (40, "orange"), (65, "amber"), (90, "yellow"), (160, "green"), (195, "cyan"), (225, "light blue"),
                   (255, "blue"), (285, "purple"), (330, "magenta"), (361, "red")):
        if h < lim: return n + (" pale" if s < 0.5 else "")


def load(path):
    root = ET.fromstring(pathlib.Path(path).read_text().lstrip("﻿"))
    seq = root.find(".//Sequence")
    state, cues, embedded = {}, collections.OrderedDict(), {}
    for cue in seq.findall("Cue"):
        if cue.get("Name") in SKIP_CUES: continue
        no = (cue.get("No") or "").strip()
        stored, parts = {}, []
        for part in cue.findall("Part"):
            parts.append({k: v for k, v in part.attrib.items() if k not in PART_SKIP})
            for ph in part.iter("Phaser"):
                stored[(ph.get("ID", "?"), ph.get("Attribute", "?"))] = value(ph, embedded)
        for k, v in stored.items():
            if v == ("release",): state.pop(k, None)
            else: state[k] = v
        cues[no] = {"no": no, "cue": {k: cue.get(k) or "" for k in CUE_KEYS}, "parts": parts, "stored": stored, "state": dict(state)}
    return {"name": seq.get("Name"), "props": dict(seq.attrib), "cues": cues, "embedded": embedded}


def grouped(changes, family, state_a, state_b):
    """changes: {(fid, attr): (old, new)} -> Counter of readable lines per family and attribute group."""
    out = collections.Counter(); col_fids = set()
    for (fid, attr), (a, b) in changes.items():
        g = GROUP.get(attr, attr)
        if g == "colour": col_fids.add(fid); continue
        out[(family(fid), g, attr, label(a), label(b))] += 1
    for fid in col_fids:
        a, b = colour(state_a, fid), colour(state_b, fid)
        if a != b: out[(family(fid), "colour", "colour", a or "nothing", b or "nothing")] += 1
    return out


def diff_values(a, b):
    return {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}


def lines(counter, limit):
    rows = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
    shown = rows if limit is None else rows[:limit]
    out = ["      %-24s %-10s x%-4d %s  ->  %s" % (f, attr if g == attr else attr, n, a, b) for (f, g, attr, a, b), n in shown]
    if limit is not None and len(rows) > limit: out.append("      ... %d more groups (--all)" % (len(rows) - limit))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 3: sys.exit(__doc__)
    limit = None if "--all" in sys.argv else 6
    A, B, family = load(args[0]), load(args[1]), families(args[2])
    report = {"before": A["name"], "after": B["name"], "sequence": {}, "cues": []}
    print("# %s%s" % (B["name"], "" if A["name"] == B["name"] else "  (was %s)" % A["name"]))
    for k in sorted(set(A["props"]) | set(B["props"])):
        if k != "Guid" and A["props"].get(k) != B["props"].get(k):
            report["sequence"][k] = [A["props"].get(k), B["props"].get(k)]
            print("  sequence %s: %r -> %r" % (k, A["props"].get(k), B["props"].get(k)))
    order = list(B["cues"]) + [n for n in A["cues"] if n not in B["cues"]]
    order.sort(key=lambda n: float(n) if n.replace(".", "", 1).isdigit() else 1e9)
    pe = collections.Counter(); deltas = collections.defaultdict(list)
    for k in set(A["embedded"]) & set(B["embedded"]):
        va, vb = A["embedded"][k], B["embedded"][k]
        if va != vb:
            pe[(k[0], family(k[1]), k[2])] += 1
            if len(va) == 1 and len(vb) == 1: deltas[(k[0], family(k[1]), k[2])].append(vb[0] - va[0])
    if pe:
        print("  presets edited since (the cues follow them, so every cue that uses them moved):")
        for (p, f, attr), n in sorted(pe.items(), key=lambda kv: (kv[0][0], -kv[1])):
            d = deltas.get((p, f, attr))
            print("      preset %-16s %-28s %-10s x%-4d%s" % (p, f, attr, n, ("  by %+.1f to %+.1f" % (min(d), max(d))) if d else ""))
        report["presets_edited"] = [[p, f, attr, n] for (p, f, attr), n in pe.items()]
    untouched, prev_ld = [], {}
    for no in order:
        a, b = A["cues"].get(no), B["cues"].get(no)
        row = {"no": no, "name": (b or a)["cue"]["Name"]}
        if a is None or b is None:
            c = b or a
            row["status"] = "added" if a is None else "deleted"
            row["stores"] = len(c["stored"])
            row["fade"] = c["parts"][0].get("CueInFade") if c["parts"] else None
            print("## %s %s  %s (%s, fade %s, trigger %s)" % (no, row["name"], row["status"].upper(),
                  "stores %d values" % len(c["stored"]) if c["stored"] else "empty hold", row["fade"], c["cue"]["TrigType"] or "Go"))
            if a is None and c["stored"]:
                prev_state = {}
                for n2, c2 in B["cues"].items():
                    if n2 == no: break
                    prev_state = c2["state"]
                g = grouped({k: (prev_state.get(k), v) for k, v in c["stored"].items() if prev_state.get(k) != v}, family, prev_state, c["state"])
                row["look_change"] = [[*k, n] for k, n in g.items()]
                print("    against the cue before it:"); print("\n".join(lines(g, limit)))
            report["cues"].append(row); continue
        meta = []
        for k in CUE_KEYS:
            if a["cue"][k] != b["cue"][k]: meta.append("%s: %r -> %r" % (k, a["cue"][k], b["cue"][k]))
        if len(a["parts"]) != len(b["parts"]): meta.append("parts: %d -> %d" % (len(a["parts"]), len(b["parts"])))
        for i, (pa, pb) in enumerate(zip(a["parts"], b["parts"])):
            for k in sorted(set(pa) | set(pb)):
                if pa.get(k) != pb.get(k): meta.append("part %d %s: %r -> %r" % (i, k, pa.get(k), pb.get(k)))
        sd, ld = diff_values(a["stored"], b["stored"]), diff_values(a["state"], b["state"])
        new_ld = {k: v for k, v in ld.items() if prev_ld.get(k) != v}
        back = len([k for k in prev_ld if k not in ld])
        carried, prev_ld = len(ld) - len(new_ld), ld
        if not meta and not sd and not new_ld and not back:
            untouched.append("%s %s%s" % (no, row["name"], " (look differs only by what tracks in)" if ld else "")); continue
        kind = "hold" if not a["stored"] else "stored"
        now = "hold" if not b["stored"] else "stored"
        row.update({"status": "changed", "was": kind, "now": now, "meta": meta})
        print("## %s %s  CHANGED (%s%s)" % (no, row["name"], kind, "" if kind == now else " -> " + now))
        for m in meta: print("    " + m)
        if sd:
            g = grouped(sd, family, a["stored"], b["stored"]); row["stored_change"] = [[*k, n] for k, n in g.items()]
            print("    what the cue stores (%d values differ):" % len(sd)); print("\n".join(lines(g, limit)))
        if new_ld:
            g = grouped(new_ld, family, a["state"], b["state"]); row["look_change"] = [[*k, n] for k, n in g.items()]
            print("    the look on stage, new in this cue (%d values; %d more track in from earlier cues):" % (len(new_ld), carried)); print("\n".join(lines(g, limit)))
        elif sd and not ld: print("    the look on stage is the same (stored differently only)")
        elif sd: print("    the look differs only by what tracks in from earlier cues (%d values)" % carried)
        if back: print("    back to the look I built for %d values that differed in the cue before" % back)
        report["cues"].append(row)
    report["untouched"] = untouched
    print("\nuntouched (%d): %s" % (len(untouched), "; ".join(untouched) or "none"))
    if "--json" in sys.argv: json.dump(report, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
