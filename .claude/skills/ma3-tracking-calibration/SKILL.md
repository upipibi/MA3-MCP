---
name: ma3-tracking-calibration
description: Use when moving lights that follow a tracked MArker on the grandMA3 (PSN from OpenFollow or another tracking system) land off the performer or the marker, when key lights or follow spots need calibrating to a tracking system, when MA's Calibrate Position or Solve gives wrong positions, or when fixture positions, MArker positions or PSN coordinates in the patch are in question.
---

# Tracking calibration on the grandMA3

A light hits a tracked point only when three things are true **in the tracking system's own frame**:

1. the light's position and rotation in the patch are the real ones;
2. the MArker is where the tracker says it is (its own patch position and every grouping above it
   add to the tracked position, so they must total zero);
3. the marks used to calibrate are where you think they are.

Nudging one of these to make up for another fixes one spot on stage and breaks the rest. Find which
of the three is wrong; do not trim.

Read with: project `CLAUDE.md` "Console safety" (it overrides this page), `ma3-console`,
`ma3-housekeeping`. Worked job with every wrong turn: `docs/jobs/2026-12-10-key-calibration/README.md`.

## 1. Read the whole chain before any math

`python3 tools/track_cal.py read <job-dir>` reads items 2 and 3 and flags a MArker that is not at zero.

| # | Link | What to read | Wrong looks like |
| --- | --- | --- | --- |
| 1 | Tracker to console | Menu > In & Out > PSN: MapX/Y/Z, InvX/Y/Z, Position XYZ against the sender's own numbers (`tools/psn_listen.py`) | numbers differ, an axis swapped |
| 2 | MArker | its own PosX/Y/Z **and** each grouping above it | every light misses by the same offset, everywhere |
| 3 | Light | own position and rotation, each grouping above it, DMX Invert, Offset Pan / Tilt | one light off; all long or short |
| 4 | Tracking camera | where it hangs, what its floor (height 0) is, how far its calibrated area reaches | marks off the floor or outside the grid read wrong |

Patch positions are **relative to the parent** (MA help, `qsg_3d_setup`). World position = own + every
grouping above. The tool adds them and refuses a rotated parent.

## 2. Ask the operator these, in these words

- "What is each mark's height above the tracking system's floor, and what did you measure from?"
  ("2 ft and 4 ft" turned out to be 0 and 23 3/8 in.)
- "When the marker was on a mark, was its floor circle on the mark, or its top?"
- "Where is the tracking camera?" Then read it from the tracker's settings anyway.

A mark's height changes its X and Y, not only its Z: from a camera that is not straight overhead, a
circle laid over a raised mark reads the floor point behind it. Half a foot of height error is most
of a foot of position error.

## 3. Marks

- **Six or more.** Four over-fit: leave-one-out was 1 to 2.5 degrees with four.
- **At least three on the tracking floor inside its calibrated area.** There the tracker is exact
  and no height is needed. Raised or far marks add spread; give them a larger `sigma`.
- Spread in width and depth. Not in a line.
- One cue per mark in one sequence, every light aimed by hand with tracking off (plain pan and tilt,
  tight iris, beam centre on the mark).

## 4. Run it

```
<job-dir>/job.json            raw show data: keep it under .cache/jobs/, never in the repo
{ "sequence": 276,
  "fixtures": {"1811": "9.5", "1812": "9.4"},        FID -> index path in the patch tree
  "markers":  {"MArker 1": "9.1.1"},                 name -> index path
  "camera":   [x, y, z],                             tracking camera, metres, tracker's frame
  "marks": [ {"cue": 1, "read": [x, y], "height": 0.0,   "placed": "exact",  "sigma": 0.15},
             {"cue": 4, "read": [x, y], "height": 0.594, "placed": "circle", "sigma": 1.0} ] }
```

Index path: position in the patch tree, counted from 1 at each level (`ma3_fixtures` row order).
`read` is each mark's X, Y from the tracker (`python3 psn_listen.py` on a machine that receives the
PSN stream; a console cannot be asked yet, `docs/GAPS.md` row 51).

| Step | Command | Needs |
| --- | --- | --- |
| Read | `python3 tools/track_cal.py read <job-dir>` | console plugin; exports the sequence through `tools/ma3_export.py` |
| Solve | `python3 tools/track_cal.py solve <job-dir> --loo` | nothing; offline |
| Write | `python3 tools/track_cal.py write <job-dir> new` | his go, **Patch window open**, a backup first; he saves the patch after (that clears his Oops list) |
| Undo | `python3 tools/track_cal.py write <job-dir> old` | same; writes the first `read` back |

A MArker that is not at zero: with the Patch window open,
`Set Root 14.10.7.1.2.<path> Property "PosZ" "-0.800"`, one property per command, so that own +
groupings = 0, 0, 0. Read it back.

## 5. Read the report before writing

| In the report | Good | Means trouble |
| --- | --- | --- |
| aim rms | under 0.5 deg | a wrong mark or a light aimed at the wrong thing |
| lights' heights and line | one pipe = one height, one line, where the rig really is | spread of metres: a bad height or a bad mark |
| marks "moved by the lights' aims" | under 0.3 m on the floor | the tracker's reading of that mark is off |
| leave one out (`--loo`) | under 1 deg | too few marks: say so, do not promise inches |

Then test with numbers, not "looks right": marker on the tracking floor, inside the grid, its height
set to a known value. A light aims at the marker's **height**: on a bare floor the pool lands
upstage of the circle by height x (distance / light height). A screenshot of the tracker's view with
its grid on measures the miss: count squares.

## Traps, each of which cost a wrong write

| Trap | Do instead |
| --- | --- |
| Solving the lights before reading the MArkers' own positions | section 1, all four links, first |
| Taking a height as given | ask what it is measured from; measure |
| Assuming the tracking camera is overhead | read its position; correct raised marks along its sight line (`"placed": "circle"`) |
| Six free numbers per light from four marks | the tool holds hang tilt near level (2 deg prior) and solves lights and marks together; get more marks |
| Checking a pan / tilt convention against a hand-nudged patch | the model in `track_cal.py` is proven; a patch somebody nudged proves nothing |
| MA's worked example (`system_test_stage.lua`, bug 32308) as a check | it is not reproducible: its fixture type is unknown |
| `Set ... Property "PosX" 2.2 "PosY" -13.2` | one property per command, value in quotes; otherwise only the first takes and the console still answers OK |
| "Sounds about right" from the operator as validation | ask for a distance and a direction, or a screenshot with the grid |
| A quick trim to pull one spot in | find which of the three is wrong |

## Not proven

- MA's own `Action "SolveCalibration"` and the `P1X..P4TILT` properties: never run by us.
- `ma3_dmx` / `ma3_values` and the address `MArker n` on a console: never run there.
- The order of RotX and RotY in MA's rotation (Z outermost is firm). Angles stay small while lights
  hang near level.
- That a MArker's groupings add to the tracked position: read from one screenshot, not benched.
