# The curve in Layout 1, redrawn as a frown with ladder 14 (2026-12-01)

Aaron: "I updated the curve group with a few more pixles, so the layout need adjusted, the curve in
the layout should be a froun, not a smile in its curve".

## What changed in the show since 2026-11-19 (read fresh on onPC)

- A new grouping, `Ladder 14`: 80 LEDs, FIDs 20665-20744, under `Pixels` (Fixture 3000) with the
  other ladders. It was already in Layout 1 (elements 2177-2256, 9 x 9 cells) but drawn as a tangle
  across the left and centre legs (`before.png`).
- Group 709 `Curve` holds 358: grid x 0..79 = ladder 14 (LED 80 at x 0, LED 1 at x 79), x 80..129 =
  ladder 9, x 130..179 = ladder 10, then x 180..268 = all 178 LEDs of 710 `Platform Top` (two per x),
  so a chase on 709 runs on from the curve into the top.
- Not in any place group still: ladder 11 (50) and the 11 LEDs each top line skips (ladders 13 and 8,
  LEDs 17-27). They stay parked where the 2026-11-19 job put them.

## Built (`curve.py`, `plan.json`, picture `preview.png`)

The 180 curve LEDs (ladders 14, 9, 10) as one arch across the `Ladder LEDs` box: x -950..-130, ends at
y -536, middle 30 higher (top edge -501, the legs end at -496). 180 LEDs in 820 px leave about 4.6 px
each, so cells are 5 x 5 (they touch, some overlap by a pixel) instead of 8 or 9. Grid x 0 on the left.
The platform-top LEDs in 709 are not drawn twice: they stay in the two top lines.

Run through onPC as the `MCP` user: backup `Christmas 2026_mcp_1201_2032`; 720 `Set Layout 1.<n>
Property` commands (Width, Height, PosX, PosY) in undo group `curve-frown`, closed (in the MCP user's
Oops list on onPC). Verified: all 180 cells where planned from a fresh read; a fresh export
(`layout1-after.xml`, local) differs from the one before only in those 180 elements; the console reads
the new position of ladder 14's LED 1. Show not saved beyond the backup.

Found on the way: `ma3_children` with `fields:["OBJECT"]` answers nothing for these elements on onPC
(it did on the console on 2026-11-19); `ID` gives the fixture number. `docs/GAPS.md` row 50.

My calls, each a re-run of `curve.py` with other constants: the arch's height (30 px; more would hit
the centre legs), 5 px cells, ladder 14 on the left as the group's grid has it.

## Second pass, the same evening: bigger cells

Aaron: "I think the LED on the curve are too small to be seen on my screen". One line of 180 cannot
be bigger than about 4.6 px in the box, so `curve.py plan --band` draws the curve two deep: LED k in
column k // 2, front row for even k, back row for odd k, 8 x 8 cells, x -900..-180, ends at y -537,
middle 21 higher (top edge -500, legs end at -496). Same frown, same left-to-right order. 720 commands
in undo group `curve-band` (closed), from a fresh export (`layout1-pass2-before.xml`, local); verified
from a fresh read and a fresh export: only the 180 curve elements changed. No new backup for this pass
(the first pass's backup is from minutes before; Oops `curve-band` then `curve-frown` reverts both).

## Group 700 `Ladder LEDs` as a map (`group700.py`, `group700-plan.json`, `group700-preview.png`)

Asked first what "half frown" meant. Aaron: "the base isnt at the front of the curve in the all leds
group", then chose "Fix group 700" (rebuild its grid as a map, curve on top, base in front, ladder 14
added; layout unchanged) and, on the picture, "go ahead with group 700".

Before: 650 LEDs, one ladder per grid row (y 0..11, ladders 7, 8, 12 and 13 sharing row 11), no
ladder 14. After: 730 LEDs on a 180 x 26 grid, no cell holding two LEDs:
- curve (group 709's order: ladder 14, 9, 10) at x = 0..179, a frown: middle at y 0, ends at y 12;
- the base from y 14 down, copied from Layout 1 as drawn (two top lines, six legs as 5 x 10 blocks,
  ladder 11 and the skipped LEDs where they are parked), one grid column per half layout cell, so the
  platform top spans about the curve's width; base LEDs sit on even columns.

Run through onPC as `MCP`: backup `Christmas 2026_mcp_1201_2047`; 1,464 commands in undo group
`group-700-map` (closed): `ClearSelection`, `Reset Selection 1 MAtricks`, `Grid x/y` + `Fixture n`
per LED, `Store Group 700 "Ladder LEDs" /Overwrite`, `ClearSelection`. Verified from a fresh read:
730 members, every grid position as planned, nothing extra; the console reads 730.

The guess to check with him: a leg is a 5 x 10 block (as in the layout), so a Y chase gets 10 steps
down a leg, not 50. If a string runs straight down a leg, make each leg one column of 50.

## Third pass: the whole box redrawn from his ramp model (`platform.py`, `plan-platform.json`, `preview-platform.png`)

Aaron: the six leg strings "are all pixles on the platform legs, and the platform as you know is all on
the right side. Look at the curve stage model with the platform top house right". The model is
`Christmas Curved Ramp (meters, per part).glb` in his Capture models folder (OneDrive). Plan view: a
half-ring ramp (outer radius 3.5 m, inner 2.65 m) from the stairs at house left (deck 0.9 m) round the
back to house right (2.44 m), landing on the back edge of the platform top (x 1.63..4.54 m, z -0.77..0.61,
turned about 11 degrees, four legs in the model). The patch has no positions (every LED at 0 / 0 / 0.4).

His answers (asked): squeeze it into the box, not a layout of its own; LED 1 of a leg is at the floor;
left / right are house directions, Center Left = center front, Center Right = center rear; "The curve
group just runs in one line, from the base with the stairs all the way up and around the top platform".

Drawn (plan view, upstage up, x to scale at 100.6 px per m, depth squashed): the curve as a half-ellipse
band two deep, 7 px cells evenly spaced by length, ends at y -418; the platform at house right
(x -429..-136, y -538..-425) with the two top strings as loops round its outline (13+12 outer, 8+7 inner,
from where the ramp lands, clockwise seen from above: corrected in the fourth pass); the six legs inside it
as 10 x 5 blocks of 6 px, LED 1 bottom-left, front row downstage; ladder 11 and the 22 skipped LEDs
parked in the ramp's hollow. Backup `Christmas 2026_mcp_1201_2104`; 2,920 commands in undo group
`platform-plan` (closed); verified from a fresh read (0 mismatches) and a fresh export (only the 730
ladder elements changed).

## Fourth pass: the platform strings' path

Aaron: "The platform LEDs dont wrap around the backside on the HR side of the platform, but they do on
the HL side". Both loops now run from where the ramp lands towards house left along the back, down the
house-left side, along the front and up the house-right side to its back corner; the back edge on the
house-right side has none. The inner loop's path is shorter, so its cells are 6 px (outer 7). `platform.py
plan` from a fresh export (`layout1-pass4-before.xml`); `run` now sends only cells that move: 532
commands in undo group `platform-loops` (closed), 0 mismatches; a fresh export differs only in 177 loop
cells (one outer cell landed where it already was). The same path is in `group700_real.py` (stored later, see below).

## Fifth pass: cells big enough to draw

Aaron: "the boxes in the layout for all those are alittle too small that they dont show up on my
screen". A screen capture of onPC's Layout 1 window showed the box empty while the ladder LEDs were lit
(Fixture 20410 at 98 %, orange): MA's layout window does not draw elements below some on-screen size;
it drew the 10-unit Tornado cells. Asked: he chose bigger overlapping cells over a layout of their own.
`platform.py plan --draw 10` keeps every cell's centre and draws it 10 x 10 (strips overlap into solid
lines; each LED shows about its pitch, 6-8 units, of its own colour). 2,920 commands in undo group
`platform-cells-10` (closed), 0 mismatches; a fresh export differs only in the 730 ladder elements. Not
seen drawn by me: onPC's Layout window was covered by the `Blocking` plugin window (another session's
work, left alone). He was also asked whether to store the real-shape grid in group 700: "Not yet".

Aaron, after the fifth pass: "That lookds great!" (2026-12-01).

## Group 700 on the real shape (`group700_real.py`, `group700-real-plan.json`, `group700-real-preview.png`)

Aaron: "yes, selection order should be updated for the LED group". Stored through onPC as `MCP`: backup
`Christmas 2026_mcp_1201_2145`; 1,464 commands in undo group `group-700-real` (closed). Verified from a
fresh read: 730 members, every grid position as planned, nothing extra; the console reads 730. Grid 180 x
131, 22 cells per metre: the ramp as a half circle (radius 3.07 m) from the stairs round the back to the
platform's back edge; the platform strings as loops (13+12 outer, 8+7 inner) from the landing towards
house left, round the front, up the house-right side; the six legs as columns under the platform's front
edge at their model x, LED 50 at the top, LED 1 at the floor; ladder 11 and the 22 skipped LEDs parked in
the bottom row. Four grid cells hold two LEDs (rounding on the ring). Still guesses: which platform string
is outer, and where ladder 11 is.
