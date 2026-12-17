# Key light position calibration from a recorded sequence (2026-12-10)

Aaron's follow-spot tracking (OpenFollow sends PSN, the console's MArker 1 follows it, the eight key
lights 1811-1818 point at the MArker) was off, and MA's Calibrate Position "would not work right".
He asked whether the MCP could do the math: "If I record all lights into a sequence, can you pull the
values and run the math yourself?"

State: **done and live (2026-12-10 evening). After the MArker offsets were zeroed (last section) Aaron
tracked a marker and answered "thats so much better".** Three writes in all; read the last two sections
first. Raw numbers (his fixture positions, the spots, the export) are in
`.cache/jobs/2026-12-10-key-calibration/`, not in the repo.

## What he did

Four targets on stage: two downstage 2 ft up, two upstage, further out, 4 ft up. Sequence 276
`Spot Calibration`, four cues: in cue n every key light is aimed by hand at target n.

## What I read

- The sequence, with `tools/ma3_export.py "Sequence 276"` (124 kB). Pan and tilt are in the export as
  `AbsolutePhys`, in degrees [C].
- Each light's position and rotation, `ma3_object "Fixture <fid>"` (`POSX..ROTZ`) [C]. The same read
  shows MA's own calibration points (`P1X..P4TILT`): all empty.
- Each target's X and Y: the OpenFollow marker placed on the target, read from OpenFollow's PSN
  multicast on its own machine with `psn_listen.py` (a plain PSN decoder). The plugin's live reads
  (`ma3_dmx`, `ma3_values`) have never run on the console, and `ma3_object "MArker 1"` is refused there.
  The console's PSN menu (Menu > In & Out > PSN, column Position XYZ) showed the same numbers, so no
  axis is mapped or inverted on the way in.
- Target heights: his 2 ft and 4 ft. The marker itself sends its own height (1.6 m), not the target's.

## The math

- Model: beam = R_fixture · Rz(pan) · Rx(tilt) · (0, 0, -1); R_fixture = Rz(RotZ) · Rx(RotX) · Ry(RotY).
  Found by `conv.py`: of 96 sign / axis / order combinations, this one makes the eight beams of the old
  patch cross (0.7 m rms; the next family 0.9 m; the worst 6.6 m). Z outermost is firm (fixture 1811:
  1.5 deg against 5.5 deg). The order of X and Y is not decided by the data; the angles are small.
- A light with DMX Invert Tilt (1811) is the same model turned 180 degrees about Z. Exact, not a fit.
- Per light: least squares over the four targets (`fit.py`, Levenberg-Marquardt, numpy only).
- **Six free numbers over-fit four targets.** Position and hang tilt trade against each other: the free
  fit moved lights 2.5 m sideways with 4 to 5 degrees of tilt. Leave-one-target-out (`cv.py`): Z
  rotation only 2.27 deg, free 2.19 deg, **a 2 degree prior on RotX / RotY 1.62 deg**. The prior fit is
  what was written. Residual at the targets: 1 to 15 in.
- MA's worked example (`system_test_stage.lua`, bug 32308) is not reproduced by this model: its fixture
  type is unknown. It is no check.
- Heights cannot be checked from four targets: any height offset gives the same residual.

## The write (proven on the console, Patch window open)

- Path of a fixture in the edit copy: `Root 14.10.7.1.2.<index path>`; `ma3_object` on that path reads
  it, so each path was checked against its FID before the write [C].
- `Set <path> Property "PosX" "2.245"`: **one property per command and the value in quotes.** With
  several pairs in one command and an unquoted negative value, only the first pair took and the
  command still answered OK [C].
- Properties: `PosX`, `PosY`, `PosZ`, `RotX`, `RotY`, `RotZ` (metres, degrees). Read back equal.
- A child's position is relative to its grouping (MA help, `qsg_3d_setup`); `Key / Wash` sits 0.4 m
  up, so `PosZ` = solved height - 0.4.
- Undo group `key-calibration`; the patch save clears the Oops list anyway. Backup before:
  `Christmas 2026_mcp_1210_2302`. The old numbers: `run.py old <fids>` writes them back.

## Open

- MArker 1 sits inside two groupings, each 0.4 m up. Not known: whether the console adds that 0.8 m to
  the tracked position. A tracking check with the marker's height set to a target's decides it; if all
  eight land long or short by the same amount, shift every PosZ once.
- The targets' X / Y came from a marker 1.6 m high over targets at 0.6 and 1.2 m. If OpenFollow uses the
  height to place X / Y, they are off by the parallax.
- Gaps for `docs/GAPS.md`: a live read of a MArker on the console (first call of `ma3_dmx` /
  `ma3_values` there, or the PSN menu's objects); `Marker` as a proven address.

## Second pass, the same evening (this is what is in the patch)

The first write was wrong and Aaron saw it at once ("its off a bit", about 3 ft at centre stage on
every light). Three things I had wrong, in the order they were found:

1. **The camera is not overhead.** OpenFollow's camera hangs on the same catwalk as the lights (its
   position is in OpenFollow's `[camera]` settings). A marker's floor circle laid over a mark on a
   raised floor reads the point where that sight line meets the stage floor, behind the mark. The
   mark is on the line from the camera through the reading, at its real height (`parallax.py`).
2. **The heights were not what I had taken them to be.** "2 ft and 4 ft" were loose. Measured:
   marks 1 and 2 are on OpenFollow's floor (height 0), marks 3 and 4 are 23 3/8 in higher. Ask what a
   height is measured from before using it.
3. **Six numbers per light from four marks over-fit** (above). The second pass solves all eight
   lights and the four marks together (`joint2.py`): aims to 0.4 deg, hang tilt held near level
   (2 deg prior), marks 1 and 2 held to the camera's line (0.3 m), marks 3 and 4 looser (1 m) because
   they sit in the corners of the picture. Result: aim rms 0.39 deg, all eight lights on one line at
   11.0 to 12.0 m, beside the camera's own position. The lights' aims put marks 3 and 4 about 0.5 to
   0.7 m further upstage than the camera does.

Weakest light: 1817, up to 20 in off on the two house-left marks. Backups: `..._1210_2302` (before any
write), `..._1210_2329` (before the second).

Still open after it: the same two items as above (the MArker's 0.8 m, and now also that four marks
are few: two or three on the main deck would tighten it).

## The real cause of "still off": the MArkers' own patch positions

After the second pass the pool still landed about 2 m house left and 2.4 m downstage of marker 2 (read
off his screenshot against OpenFollow's 4 ft grid). The lights were not the cause. The two MArker
fixtures had position offsets of their own in the patch, and the console adds a moving MArker's patch
position (and its groupings') to the tracked position:

| | PosX | PosY | PosZ |
| --- | --- | --- | --- |
| MArker 1 | 0 | -3.6 | 0.3 |
| MArker 2 | -1.6 | -3.7 | -0.1 |

Earlier hand-nudging, most likely: the old light positions sat about 3.5 m downstage of the true
ones, the same amount. Both are now `0, 0, -0.8` (`markers.py new`; `markers.py old` puts the old
values back): the two groupings above them are 0.4 m up each. That the groupings add is read from the
same screenshot (the pool's downstage offset fits -3.7 m plus the effect of +0.7 m of height), so it
is evidence, not proof.

How they were read: `ma3_object "MArker 1"` is refused on the console, but the live patch has index
paths like the edit copy: `Root 14.9.7.1.2.<index path>` (live), `Root 14.10.7.1.2.<index path>`
(edit copy, Patch window open). First console use of the live path, on a Fixture-class object [C].

**Lesson: read every object in the chain before solving.** Lights, their groupings, the MArkers and
the MArkers' groupings all carry a position. I read the lights and the groupings and not the MArkers.

## Paused here (2026-12-10 evening)

The show is saved. After the MArkers were zeroed, 1815 and 1818 on marker 1 at downstage centre landed
about 2 ft upstage and 1 ft house right of the marker (his screenshot, counted on the 4 ft grid). That
is what four marks give (leave-one-out 1 to 2.5 deg). Next: three marks on the gridded floor, cues 5
to 7, then the tool. The scripts in this folder are the record of the day; **use `tools/track_cal.py`
and `tools/psn_listen.py` from now on** (same math, one file, any number of marks; it reproduces what
is in the patch to 1 mm and 0.01 deg from the original patch as a start).
