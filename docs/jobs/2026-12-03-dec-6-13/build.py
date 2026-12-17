#!/usr/bin/env python3
"""Program the Dec 6 songs (Sequences 20-24) and the Dec 13 songs (25-27) from Aaron's own cues on the current rig.

Same method as the Nov 29 songs (docs/jobs/2026-11-21-nov29-songs/build.py), with what his edits to
those songs taught (docs/PROGRAMMING-STYLE.md, last section) and with the song heard first
(tools/song_sections.py: loudness and drums per section of the Planning Center recording).

- One cue per item of the Planning Center sequence, plain section names; an energy word only where
  his own earlier cue list of the song has it at the same place (Holy Forever, Easter 2026).
- Each stored cue is a status copy of the cue in ONE finished song of his that plays the same role.
- No `-> Follows` cues. A donor's follow cue used as a look is set back to Go.
- Holds are empty cues, 2 s. Sent through the console's plugin, so a hold is a copy of an empty cue
  (Sequence 4 Cue 1), never a Store: Store would take whatever is in Aaron's programmer.
- `verify` reads the songs back a page at a time (tools/ma3_export.py); it needs plugin 0.2.0-alpha.10 or later.

usage: build.py plan | run [seq ...] | verify [seq ...]"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, "..", "..", "..")
H = None      # a hold
EMPTY = (4, 1)  # Sequence 4 Cue 1: an empty placeholder cue (checked 2026-12-03, export holds no values)
GO = "Go"
# a cue: (name, donor cue or H, donor cue's name, optional trigger to force)
SONGS = [
 {"seq": 20, "title": "The First Noel (Highlands Worship)", "donor": 1, "donor_name": "One True God", "cues": [
   ("Start - The First Noel", 23, "Ending"), ("Intro", H), ("Intro", 2, "All In"), ("Verse 1", 4, "Verse 1"), ("Chorus", 6, "Chorus"), ("Tag", H),
   ("Verse 2", 9, "Verse 2"), ("Chorus", 12, "All In"), ("Chorus", 13, "-> Follows", GO), ("Tag", H), ("Tag", H), ("Chorus", 18, "Bridge / Hits"),
   ("Chorus", H), ("Tag", H), ("Outro", H), ("Outro", H), ("Ending", 23, "Ending")]},
 {"seq": 21, "title": "Repeat The Sounding Joy", "donor": 15, "donor_name": "Stand In Your Love", "cues": [
   ("Start - Repeat The Sounding Joy", 1, "Start - Stand In Your Love"), ("Intro", H), ("Verse 1", 2, "-> Follows", GO), ("Interlude", H),
   ("Verse 2", 6, "Interlude / All In"), ("Chorus", 9, "Chorus"), ("Post Chorus", H), ("Turnaround", H), ("Verse 3", 8, "Verse"), ("Chorus", 13, "Chorus"),
   ("Post Chorus", H), ("Interlude", 11, "Bridge / Breakdown"), ("Bridge", H), ("Bridge", 15, "Interlude"), ("Chorus", 16, "-> Follows", GO), ("Post Chorus", H),
   ("Tag", H), ("Tag", H), ("Outro", H), ("Outro", 19, "Instrumental / Breakdown"), ("Ending", H), ("Joy To The World", H), ("End", 26, "Ending")]},
 {"seq": 22, "title": "Holy Forever (Christmas)", "donor": 3, "donor_name": "I Speak Jesus", "cues": [
   ("Start - Holy Forever", 1, "Start - I Speak Jesus"), ("Intro", H), ("Verse 1", H), ("Pre Chorus 1", 2, "-> Follows", GO), ("Pre Chorus 2", H), ("Chorus 1", H),
   ("Verse 2 / Drums In", 7, "Verse 3 / Drums In"), ("Chorus 1 / All In", 8, "Chorus"), ("Chorus 2", H), ("Pre Chorus 1", 10, "Breakdown / Bridge"),
   ("Pre Chorus 2", 12, "Bridge / Build"), ("Pre Chorus 1", 13, "Chorus / All In"), ("Pre Chorus 2", H), ("Chorus 1", 14, "-> Follows", GO), ("Chorus 2", H),
   ("Tag / Breakdown", 16, "Breakdown"), ("Tag", H), ("Tag", H), ("End", 1, "Start - I Speak Jesus")]},
 {"seq": 23, "title": "O Come All Ye Faithful (His Name Shall Be)", "donor": 5, "donor_name": "Goodness Of God", "cues": [
   ("Start - O Come All Ye Faithful", 1, "Start - Goodness of God"), ("Intro", H), ("Verse 1", H), ("Chorus", 2, "-> Follows", GO), ("Turnaround", H),
   ("Verse 2", 5, "Chorus / Drums In"), ("Chorus", 6, "Verse 2"), ("Refrain", 7, "Chorus"), ("Refrain", 10, "Bridge"), ("Verse 3", 12, "Interlude / Breakdown"),
   ("Vamp", H), ("Chorus", 14, "Vamp / Build"), ("Refrain", H), ("Bridge", 15, "Chorus / All In"), ("Chorus", H), ("Vamp", H), ("Chorus", H), ("Refrain", H),
   ("Bridge", H), ("Ending", 18, "End")]},
 {"seq": 24, "title": "Angels We Have Heard On High-Kim Walker", "donor": 8, "donor_name": "Abide", "cues": [
   ("Start - Angels We Have Heard On High", 1, "Start - Abide"), ("Verse 1", 2, "-> Follows", GO), ("Chorus", 5, "Chorus 1"), ("Interlude", 7, "Verse 2 / Drums In"),
   ("Verse 2", H), ("Chorus", 8, "Chorus 1"), ("Chorus", H), ("Interlude", H), ("Verse 3", 10, "Turnaround / Breakdown"), ("Chorus", 13, "Build"),
   ("Chorus", 14, "Chorus 1"), ("Outro", H), ("Ending", 1, "Start - Abide")]},
 # ---- Dec 13 (plan 91338106). Sequence 12 Manger to the Cross is his own and is not touched.
 # Sequence 25 The Blessing was built and then deleted the same day: it plays under child blessings, on the Message look.
 {"seq": 26, "group": "dec13", "title": "Joy to the World (Unspeakable Joy)", "donor": 2, "donor_name": "Highest Praise", "cues": [
   ("Start - Joy to the World", 20, "Chorus / Breakdown"), ("Intro", H), ("Verse 1", 7, "interlude"), ("Turnaround", H), ("Verse 2", 10, "Vamp / Chorus"),
   ("Interlude", H), ("Chorus 1", 12, "Bridge 1"), ("Chorus 2", 13, "-> Follows", GO), ("Verse 3", 8, "Verse 3"), ("Vamp", H), ("Chorus 1", 21, "All In"),
   ("Chorus 2", H), ("Outro", 22, "Breakdown / Chorus"), ("Ending", 20, "Chorus / Breakdown")]},
 {"seq": 27, "group": "dec13", "title": "Christmas Carol Medley", "donor": 8, "donor_name": "Abide", "cues": [
   ("Start - Christmas Carol Medley", 1, "Start - Abide"), ("Intro", H), ("Verse 1", 2, "-> Follows", GO), ("Chorus 1", 5, "Chorus 1"),
   ("Verse 2", 10, "Turnaround / Breakdown"), ("Chorus 2", 8, "Chorus 1"), ("Chorus 2", H), ("Vamp", H), ("Verse 3", 10, "Turnaround / Breakdown"),
   ("Chorus 3", 13, "Build"), ("Vamp", H), ("Verse 4", 17, "Interlude / Breakdown"), ("Verse 5", 18, "-> Follows", GO), ("Interlude", 12, "Drums In"),
   ("Verse 6", 14, "Chorus 1"), ("Outro", H), ("Ending", 1, "Start - Abide")]},
]
def call(tool, args):
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "mcp_call.py"), tool, json.dumps(args)], capture_output=True, text=True, timeout=300); time.sleep(0.3)
    if r.returncode == 2: sys.exit(f"{tool}: {r.stderr.strip()[-300:]}")
    return json.loads(r.stdout)
def timing(seq): return {c["cue"]: c for c in call("ma3_cue_timing", {"sequence": seq}).get("cues", [])}
def commands(song):
    out = []; S = song["seq"]
    for n, c in enumerate(song["cues"], 1):
        name, src = c[0], c[1]
        if src is H:
            out += [f'Copy Sequence {EMPTY[0]} Cue {EMPTY[1]} At Sequence {S} Cue {n} /CopyCueSource "Status"',
                    f'Label Sequence {S} Cue {n} "{name}"', f'Set Sequence {S} Cue {n} Part 0 Property "CueInFade" 2']
        else:
            # ForceRelease: a value that tracks in and that the source look does not hold is released, so the cue equals its source look.
            out += [f'Copy Sequence {song["donor"]} Cue {src} At Sequence {S} Cue {n} /CopyCueSource "Status"' + (' /CopyCueDestination "Overwrite"' if n == 1 else ' /CopyCueDestination "ForceRelease"'),
                    f'Label Sequence {S} Cue {n} "{name}"']
            if len(c) > 3: out.append(f'Set Sequence {S} Cue {n} Property "TrigType" "{c[3]}"')
    return out
mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
only = [int(a) for a in sys.argv[2:]]
songs = [s for s in SONGS if not only or s["seq"] in only]
if mode == "plan":
    for s in songs:
        stored = sum(1 for c in s["cues"] if c[1] is not H)
        print(f'Sequence {s["seq"]} {s["title"]}: {len(s["cues"])} cues, {stored} stored, {len(s["cues"]) - stored} holds, from {s["donor"]} {s["donor_name"]} ({len(commands(s))} commands)')
        print("   " + " | ".join(f'{n} {c[0]}' + (f' <{c[1]}' if c[1] is not H else '') for n, c in enumerate(s["cues"], 1)))
elif mode == "run":
    running = [r["no"] for r in call("ma3_playbacks", {"executors": False})["rows"]]
    for s in songs:
        if s["seq"] in running or s["donor"] in running: sys.exit(f'Sequence {s["seq"]} or its donor {s["donor"]} is running: not now')
        tgt, don = timing(s["seq"]), timing(s["donor"])
        if [(k, v["name"]) for k, v in tgt.items()] != [(1, "Cue 1")]: sys.exit(f'Sequence {s["seq"]} is not the empty one-cue sequence any more: {list(tgt.items())[:3]}')
        bad = [(c[1], c[2], don.get(c[1], {}).get("name")) for c in s["cues"] if c[1] is not H and don.get(c[1], {}).get("name", "").strip() != c[2].strip()]
        if bad: sys.exit(f'donor cues moved in Sequence {s["donor"]}: {bad}')
    empty = timing(EMPTY[0])
    if [(k, v["name"]) for k, v in empty.items()] != [(1, "Cue 1")]: sys.exit(f"Sequence {EMPTY[0]} is not the empty placeholder any more")
    for s in songs:
        cmds = commands(s); G = f'{s.get("group", "dec6")}-{s["seq"]}'; sent = 0
        for i in range(0, len(cmds), 200):
            r = call("ma3_commands", {"commands": cmds[i:i + 200], "undo_group": G, "stop_on_error": True, **({"close_undo": True} if i + 200 >= len(cmds) else {})})
            badr = [(x.get("command"), x.get("result")) for x in r.get("results", []) if x.get("result") != "OK"]
            sent += r.get("sent", 0)
            if badr or r.get("sent") != r.get("total"): print("STOPPED", s["seq"], badr[:3], {k: v for k, v in r.items() if k != "results"}); sys.exit(1)
        print(f'Sequence {s["seq"]} {s["title"]}: {sent} commands sent, undo group {G}')
elif mode == "verify":
    # Exports are read a page at a time by tools/ma3_export.py (plugin 0.2.0-alpha.10 and later). It refuses an older
    # plugin: on 2026-12-03 whole-file exports on alpha.9 took the console down while this check was running.
    W = os.path.join(REPO, "docs", "research", "shows", "christmas-2026-study", "dec6"); os.makedirs(W, exist_ok=True); ok_all = True
    FIX = os.path.join(W, "..", "fixtures.json")
    def looks(num):
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "ma3_export.py"), f"Sequence {num}", f"{W}/seq{num}.xml", "--max-growth-mb", "10"], capture_output=True, text=True, timeout=1200)
        if r.returncode: sys.exit(f"export of Sequence {num} stopped: {r.stderr.strip()[-400:]}")
        info = json.loads(r.stdout)
        subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "song_looks.py"), f"{W}/seq{num}.xml", FIX, "--json", f"{W}/looks{num}.json"], capture_output=True)
        cues = json.load(open(f"{W}/looks{num}.json"))["cues"]
        print(f'   export Sequence {num}: {info["raw_bytes"] / 1e6:.1f} MB in {info["pages"]} pages, {len(cues)} cues; station Lua memory {info["lua_kb_start"]} > {info["lua_kb_end"]} kB (peak {info["lua_kb_peak"]})')
        return cues
    for s in songs:
        t = timing(s["seq"]); don = timing(s["donor"])
        new = looks(s["seq"]); old = {int(c["no"]): c for c in looks(s["donor"]) if c["no"].isdigit()}
        problems = []; values_checked = 0; unread = []
        if len(t) != len(s["cues"]): problems.append(f"{len(t)} cues, planned {len(s['cues'])}")
        for n, c in enumerate(s["cues"], 1):
            if t.get(n, {}).get("name") != c[0]: problems.append(f"cue {n} is named {t.get(n, {}).get('name')!r}")
            got = new[n - 1] if n - 1 < len(new) else None
            if c[1] is H:
                if got is not None and got["changes"]: problems.append(f"hold {n} stores values")
                if t.get(n, {}).get("in_fade") != 2: problems.append(f"hold {n} fade {t.get(n, {}).get('in_fade')}")
                if t.get(n, {}).get("trigger") != "Go": problems.append(f"hold {n} trigger {t.get(n, {}).get('trigger')}")
            else:
                want = c[3] if len(c) > 3 else don[c[1]]["trigger"]
                if t.get(n, {}).get("trigger") != want: problems.append(f"cue {n} trigger {t.get(n, {}).get('trigger')}, wanted {want}")
                if t.get(n, {}).get("in_fade") != don[c[1]]["in_fade"]: problems.append(f"cue {n} fade differs from its source")
                if got is None or c[1] not in old: unread.append(n)
                elif got["state"] != old[c[1]]["state"]: problems.append(f"cue {n} does not equal {s['donor_name']} cue {c[1]}")
                else: values_checked += 1
        # his fix to the Nov 29 songs: cue 1 holds every family the song uses
        fam1 = set(new[0]["state"]); famall = set().union(*[set(c["state"]) for c in old.values()])
        # a family his own donor song leaves out of its cue 1 is his choice (it rests at its default), so it is a note
        lacks = sorted(famall - fam1); own = sorted(famall - set(old[1]["state"])) if 1 in old else []
        if [f for f in lacks if f not in own]: problems.append(f"cue 1 lacks {lacks[:5]}")
        elif lacks: print(f"   note: cue 1 does not store {lacks}, the same as {s['donor_name']} cue 1")
        moving = [f for f, v in new[0]["state"].items() if "phaser" in json.dumps(v)]
        ok_all &= not problems
        print(f'Sequence {s["seq"]} {s["title"]}: {len(t)} cues;', "all as planned" if not problems else problems[:8])
        print(f'   values equal to the donor look in {values_checked} stored cues; not read back: {unread or "none"}; cue 1 families: {len(fam1)}; moving in cue 1: {moving or "nothing"}')
        print("   " + " | ".join(f'{n} {c["name"]}{" [F]" if c["trigger"] == "Follow" else ""} {c["in_fade"]:g}s' for n, c in sorted(t.items())))
    print("VERIFIED" if ok_all else "MISMATCH")
