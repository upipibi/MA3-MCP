#!/usr/bin/env python3
"""Energy map of a song from its recording, and from its drum stem when there is one.

The MCP cannot hear a song. Planning Center holds the reference recording and, for most songs,
rehearsal stems (`Drums rehmix.mp3`). Loudness over time of the full mix gives the song's arc;
the drum stem gives the events Aaron names cues after: drums in, breakdown, all in, drums out.

    python3 -I tools/song_energy.py <recording.mp3> [--drums <drums.mp3>] [--window 5] [--json out.json]

Needs ffmpeg on the path. Audio files are never committed (keep them under .cache/).

What it is not: it does not know section names. Times are matched to the Planning Center
sequence by hand (or by bar counts from the chart) until that is built. The recording is the
artist's, not the band's: it is the map the band rehearses to, not what they played.
"""
import argparse
import json
import math
import struct
import subprocess

RATE = 8000


def envelope(path, window):
    """RMS level in dBFS for each `window` seconds of the file, and its length in seconds."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    count = len(raw) // 2
    samples = struct.unpack("<%dh" % count, raw[:count * 2])
    size = int(window * RATE)
    levels = []
    for start in range(0, count, size):
        chunk = samples[start:start + size]
        if not chunk:
            break
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk))
        levels.append(20 * math.log10(max(rms, 1) / 32768))
    return levels, count / RATE


def percentile(values, share):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def bands(levels, low_gap, high_gap):
    """Each window as 'out', 'light' or 'full', measured against the loud part of the same file."""
    top = percentile(levels, 0.9)
    out = []
    for level in levels:
        if level < top - low_gap:
            out.append("out")
        elif level < top - high_gap:
            out.append("light")
        else:
            out.append("full")
    return out


def events(states, window, min_windows=2):
    """Where the state changes and stays changed for `min_windows` windows."""
    found = []
    current = states[0]
    index = 1
    while index < len(states):
        state = states[index]
        if state != current and states[index:index + min_windows] == [state] * min(min_windows, len(states) - index):
            found.append({"at": index * window, "from": current, "to": state})
            current = state
        index += 1
    return found


def clock(seconds):
    return "%d:%02d" % (seconds // 60, seconds % 60)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("recording")
    parser.add_argument("--drums")
    parser.add_argument("--window", type=float, default=5.0)
    parser.add_argument("--json")
    args = parser.parse_args()

    mix, length = envelope(args.recording, args.window)
    mix_state = bands(mix, low_gap=9, high_gap=3.5)
    result = {"recording": args.recording, "seconds": round(length), "window": args.window,
              "mix_db": [round(v, 1) for v in mix], "mix_state": mix_state}

    drums = drum_state = None
    if args.drums:
        drums, _ = envelope(args.drums, args.window)
        drum_state = bands(drums, low_gap=8, high_gap=3.5)
        result.update({"drums": args.drums, "drums_db": [round(v, 1) for v in drums],
                       "drum_state": drum_state, "drum_events": events(drum_state, args.window)})
    result["mix_events"] = events(mix_state, args.window)

    print("%s  %s" % (args.recording.split("/")[-1], clock(int(length))))
    floor = percentile(mix, 0.9) - 30
    for index, level in enumerate(mix):
        line = "%5s  mix %6.1f %-5s %-30s" % (clock(int(index * args.window)), level, mix_state[index],
                                           "#" * max(0, int(level - floor)))
        if drums and index < len(drums):
            line += " drums %6.1f %s" % (drums[index], drum_state[index])
        print(line)
    if drum_state:
        print("\nDrum events (state held two windows or more):")
        for event in result["drum_events"]:
            print("  %5s  %s -> %s" % (clock(int(event["at"])), event["from"], event["to"]))
    print("\nMix events:")
    for event in result["mix_events"]:
        print("  %5s  %s -> %s" % (clock(int(event["at"])), event["from"], event["to"]))

    if args.json:
        with open(args.json, "w") as handle:
            json.dump(result, handle, indent=1)


if __name__ == "__main__":
    main()
