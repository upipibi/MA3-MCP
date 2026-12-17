# Ramp pixels in Layout 1: old curve cells out, six new strings in (2026-12-10)

Aaron: "The LEDs on the steps and cuved parts are gone. The pixels we just patched are taking their place.
The first three start center on the curve, and go house right left. The second three also start cetner on
the curve, and go house left to right, up to the platform and across the front, but not around the far house
right corner and back", then "we doint need to unpatch the curved LEDs just, clean up groups and the layout".
The pixels are the six strings of `../2026-12-10-left-platform-pixels/` (FID 100010-100609).

## Done: Layout 1 (`ramp.py`, `plan.json`, `preview.png`)

Through the console's plugin, layout commands only (no selection, no programmer). Backup
`Christmas 2026_mcp_1210_1902`; 1,087 commands in undo group `ramp-pixels` (closed; it is in Aaron's Oops
list). Verified from a fresh read (0 mismatches) and a fresh export: 2,264 elements before, 2,684 after;
elements outside the job differ only in `Selected` (his own selection).

- Deleted the 180 cells of ladders 9, 10 and 14 (`Delete Layout 1.2177 Thru 2256 /NC`, then
  `2026 Thru 2125`). The fixtures stay patched.
- Added 600 cells (`Assign Fixture 100010 Thru 100109 At Layout 1`, one command per string), elements
  2085-2684, 10 x 10, bar and name hidden like the ladder cells.
- Run A (Grp 35 > 36 > 37) from the middle of the curve to the house-left end, three deep.
- Run B (Grp 38 > 39 > 40) from the middle to the house-right end two deep (138 pixels), then 41 along
  the platform's back to the house-left side, 39 down that side, 82 along the front to the house-right
  front corner.
- The platform block that stays (ladders 7, 8, 12, 13 and the six legs, 478 cells) moved up 9 units so
  run B's front line has room.

## My calls, each a re-run of `ramp.py` with other constants

- The three strings of a run are in series (300 pixels in a line), not three parallel lines.
- The platform's own strings and the legs are still on the rig.
- Each run is spaced evenly along its path; run B's split between curve, back, side and front follows
  the real lengths in his ramp model (4.8 / 1.4 / 1.4 / 2.9 m). Where the steps are in run A is not known.
- Run B reaches the front by the platform's house-left side.

## Not done

- Groups 700 `Ladder LEDs` and 709 `Curve` still hold the 180 old curve LEDs and none of the new
  pixels. Storing a group takes the selection of the user the plugin runs as, which on the console is
  Aaron: waits for his word.
- Groups 819 / 820 (`Ladder 9`, `Ladder 10`) and any group of ladder 14 are left as they are.
- Every song's curve look is stored on the old ladder fixtures; the new pixels have no cue values.
  MA's `Clone` could carry them over (not benched).

## Proven on the way [O then C]

- `Delete Layout n.a Thru b /NC` removes elements and the later ones move down.
- `Assign Fixture a Thru b At Layout n` appends one element per fixture in fixture order, 50 x 50,
  with `VisibilityBar` on; one `Set Layout n.a Thru b Property ...` with several pairs fixes that.
- The plan needs a patch read; the copy used is in `.cache/jobs/2026-12-10-ramp-pixels-layout/` (not
  in the repository).

## Second pass, the same hour (`ramp2.py`, `plan2.json`, `preview2.png`)

Aaron: "The right half in the layout looks like two rows instaed of one, and the cornerd when the cuve leds
meet the platform is all garbled". Only the new cells moved (448 of the 600), undo group `ramp-pixels-2`
(closed), read back with 0 mismatches:

- the curve is one row on both halves, 138 pixels each side of the middle;
- the curve's ends sit 20 units higher, so at the landing it no longer lies on run B's line along the
  platform's back (the two-deep band had also fanned out there);
- run A's other 162 pixels are drawn as the steps: six rows of 27 across the ramp's width under its
  house-left end, snaking. A guess from the numbers (27 pixels at 30 a metre is the ramp's 0.85 m width;
  six steps make the deck's 0.9 m; and run B's 162 pixels after the curve match the platform's back,
  side and front at the same pitch).

## Third pass (`ramp3.py`, `plan3.json`, `preview3.png`): the strings are rows

Aaron: "its 3 rows, but it didnt look like 3 rows". **Each string is its own row**: three parallel rows of
100 on each half, not one line of 300. The series reading of the first two passes was wrong, and so was the
"steps" block of the second (it rested on that reading). Undo group `ramp-pixels-3` (closed), read back
with 0 mismatches:

- rows 12 units apart with 10-unit cells, so three lines show;
- the curve is now an arch left of the platform (x -945 .. -437) with straight legs: the box is too low
  for three rows above the platform's back and three below its front;
- Grp 35 / 36 / 37 (outer, middle, inner) from the middle of the arch down its house-left side;
- Grp 38 / 39 / 40 from the middle down the house-right side of the arch, which is the platform's
  house-left side, then along the platform's front to the house-right front corner; the piece along the
  platform's back is not drawn;
- the platform block that stays moved up another 26 units (35 from its 2026-12-01 place).

Guesses left: which string is the outer row; that every row's pixels are evenly spaced; where the steps
are in rows 35-37.
