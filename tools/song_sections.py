#!/usr/bin/env python3
"""Energy of each section of a song: how loud it is and what the drums do in it.

Step two of hearing a song (step one is tools/song_energy.py). The section start times come from
a timed transcript of the recording:

    ffmpeg -i recording.mp3 -ac 1 -ar 16000 rec16k.wav
    whisper-cli -m ~/.cache/whisper-cpp/ggml-large-v3-turbo.bin -f rec16k.wav -l en -oj -of whisper

Each lyric line then has a time, and the Planning Center sequence says which section a line opens.
That match is written by hand into a sections file (the transcript loops on long instrumental
endings, so the tail is placed from the loudness curve):

    [["Intro", 0], ["Verse 1", 20], ["Pre Chorus 1", 45], ..., ["End", 335]]

    python3 -I tools/song_sections.py sections.json recording.mp3 [--drums drums.mp3] [--json out.json]

Per section: mean level of the full mix against the loud part of the song, and whether the drum
stem is in. `level` is one of low / mid / high / peak; `drums` is out / light / full; `move` says
what changed from the section before (lift, drop, drums in, drums out, breakdown, all in).
The recording is the artist's: it is what the band rehearses to, not what the band played.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from song_energy import envelope, percentile, clock  # noqa: E402

LEVELS = ["low", "mid", "high", "peak"]


def mean(values):
    return sum(values) / len(values) if values else -90.0


def level_of(gap):
    """gap = dB below the loud part of the song (0 = as loud as it gets)."""
    if gap <= 1.5:
        return "peak"
    if gap <= 4:
        return "high"
    if gap <= 8:
        return "mid"
    return "low"


def drums_of(gap):
    if gap <= 3.5:
        return "full"
    if gap <= 8:
        return "light"
    return "out"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("sections")
    parser.add_argument("recording")
    parser.add_argument("--drums")
    parser.add_argument("--json")
    args = parser.parse_args()

    sections = json.load(open(args.sections))
    mix, length = envelope(args.recording, 1.0)
    top = percentile(mix, 0.9)
    drums = drum_top = None
    if args.drums:
        drums, _ = envelope(args.drums, 1.0)
        drum_top = percentile(drums, 0.9)

    rows = []
    for index, (name, start) in enumerate(sections):
        end = sections[index + 1][1] if index + 1 < len(sections) else length
        # leave the first and last second out: the boundaries are placed to a second or two
        lo, hi = int(start) + (1 if end - start > 4 else 0), int(end) - (1 if end - start > 4 else 0)
        gap = top - mean(mix[lo:hi])
        row = {"section": name, "start": start, "seconds": round(end - start), "mix_gap_db": round(gap, 1),
               "level": level_of(gap)}
        if drums:
            row["drums_gap_db"] = round(drum_top - mean(drums[lo:hi]), 1)
            row["drums"] = drums_of(row["drums_gap_db"])
            # a section that starts without drums and ends with them, or the other way round
            third = max(1, (hi - lo) // 3)
            head = drums_of(drum_top - mean(drums[lo:lo + third]))
            tail = drums_of(drum_top - mean(drums[hi - third:hi]))
            if head != tail:
                row["drums"] = "%s > %s" % (head, tail)
        rows.append(row)

    previous = None
    for row in rows:
        moves = []
        if previous:
            step = LEVELS.index(row["level"]) - LEVELS.index(previous["level"])
            was, now = previous.get("drums", "").split(" > ")[-1], row.get("drums", "").split(" > ")[0]
            if step >= 2 or (step == 1 and row["level"] == "peak"):
                moves.append("all in" if row["level"] == "peak" else "lift")
            elif step == 1:
                moves.append("lift")
            elif step <= -2:
                moves.append("breakdown")
            elif step == -1:
                moves.append("drop")
            if drums and was != now:
                if now == "out":
                    moves.append("drums out")
                elif was == "out":
                    moves.append("drums in")
            if " > " in row.get("drums", ""):
                moves.append("drums change inside")
        row["move"] = ", ".join(moves)
        previous = row

    print("%-5s %-22s %4s  %-5s %6s  %-14s %s" % ("at", "section", "sec", "level", "dB", "drums", "move"))
    for row in rows:
        print("%-5s %-22s %4d  %-5s %6.1f  %-14s %s" % (clock(int(row["start"])), row["section"], row["seconds"],
                                                     row["level"], -row["mix_gap_db"], row.get("drums", ""), row["move"]))
    if args.json:
        with open(args.json, "w") as handle:
            json.dump({"recording": args.recording, "seconds": round(length), "sections": rows}, handle, indent=1)


if __name__ == "__main__":
    main()
