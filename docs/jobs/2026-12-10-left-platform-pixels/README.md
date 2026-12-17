# Left Platform pixels added to the patch by command (2026-12-10)

Aaron: "Can you repatch left and right platforms ... start at univers 80", then a screenshot of the one
pixel controller that is up: Art-Net, unicast, four universes of 300 channels. So this job started as the four
strings of that controller and grew to six. The Right Platform waits for its controller.

## What was added (console, edit copy of the patch, read back with `ma3_fixtures`: 0 mismatches)

`Pixels` (FID 3000) > `Platforms` (30000) > `Left Platform` (30001) > four groupings, 100 pixels each,
`### LED - RGB`, mode `2 8 bit`:

| Grouping | FID | Pixel FIDs | Patch |
| --- | --- | --- | --- |
| Grp 35 | 30035 | 100010-100109 | 80.001-80.298 |
| Grp 36 | 30036 | 100110-100209 | 81.001-81.298 |
| Grp 37 | 30037 | 100210-100309 | 82.001-82.298 |
| Grp 38 | 30038 | 100310-100409 | 83.001-83.298 |
| Grp 39 | 30039 | 100410-100509 | 84.001-84.298 |
| Grp 40 | 30040 | 100510-100609 | 85.001-85.298 |

Grp 39 and 40 were added later the same day (Aaron: "they wired up 6"), after he had saved the first
four; backup before them `Christmas 2026_mcp_1210_1735`. The controller listens on six universes.
A Right Platform would start at universe 86 and FID 100610.

Pixel FIDs and string names are last year's (`docs/research/shows/christmas-2025.md`). The grouping FIDs
are new: last year's 100000-100002 are taken by the MArkers and the Stage. "Left" is a guess (last
year's lower universes were the left platform). Backup before: `Christmas 2026_mcp_1210_1725`.
Script: `plat.py <1..6>` prints one `ma3_commands` request per string (648 commands in all, about 1 s
per request). The patch save is Aaron's; a patch save clears the Oops list.

Not done: the output. The console sent sACN for universes 1-79 only (capture on the lighting network,
same day), and the controller listens for Art-Net universes 17-20. It needs an Art-Net row (local 80,
amount 4, unicast to the controller) or a change on the controller.

## Proven syntax: adding fixtures by command [O 2026-12-10, then C]

Benched on an onPC outside the session, then run on the console with the Patch window open.

- **Paths are index paths.** `Root 14.10.7.1.2` is the edit copy's fixture list (`7` Stages, stage 1,
  `2` Fixtures); `.8` is the eighth top-level entry. `Addr()` prints FIDs in place of indexes
  (`14.10.7.1.2.3000`) and that form is **not** a valid command path: it made stray fixtures.
- `Store <path>.<count+1> /NC` creates one blank fixture as the next child. One command per fixture:
  `Store <a> Thru <b>` with full paths creates only the two ends.
- `Assign FixtureType "### Grouping" At <path>` for a grouping.
- `Assign Root 14.10.6.5.6.2 At <path>.1 Thru <path>.100` assigns a DMX mode object and sets type and
  mode together (`6` FixtureTypes, type 5, `6` DMXModes, mode 2). `Assign FixtureType "<name>" At
  <range>` with full paths answered OK and set nothing. The `Mode` property takes only a handle string
  (`#...`), which needs Lua; names, numbers and addresses are refused or ignored.
- `Set <range> Property "Patch" "80.1"` patches the range in a row by footprint; `"FID" 100010` counts
  up; `"Name"` sets all. Several pairs in one `Set` work (`"Name" "X" "FID" 30000`).
- A grouping's index path stays valid after it gets a FID.
- `Delete <path> /NC` removes a fixture and its children.

## Traps found on the bench

- **Any `cd` that leaves the patch applies the edit copy at once, with no prompt** (`cd Root`, and
  `cd Stage 1.2`, which resolves to the live patch). On the console that would apply his unsaved patch
  edits and clear Oops. Send no `cd` to a console; full paths need none.
- `Patch()` is the edit copy only while the command line's destination is inside the patch; from Root
  it returns the live patch even with the window open. A comparison "edit against live" made from Root
  compares live with live.
- `Store <n>` on an existing grouping appends a blank child to it.
- With relative numbers after a `cd` (MA's own test style), `Store 1 Thru 3` does create three; inside
  an existing grouping reached with `cd Fixture 3000`, `Store 3` answered "Cannot Create Object".
- The bench left four blank fixtures in the bench station's own copy of the show for a few minutes;
  they were deleted and the clean patch applied (19 top-level entries, as before). The console was not
  touched by the bench.
