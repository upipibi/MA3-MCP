# Macros to move tagged timecode shows between slot 1 and slot 2 (2026-12-17)

Aaron: "I need a macro that makes it quick to switch timecodes from timecode 1 to timecode 2. Maybe
based on if a timecode as a tag?" Then: "on console, I'll tag them with 'backup'".

## What is on the console

- Tag 1 `backup`, made and assigned by Aaron to Timecode 1-15. Timecode 23 and 36-40 carry no tag.
- `Macro 40` `TC Slot 1`: `Set Timecode 1 Thru Property 'TCSlot' 1 If Tag 'backup'`
- `Macro 41` `TC Slot 2`: `Set Timecode 1 Thru Property 'TCSlot' 2 If Tag 'backup'`
- Two macros and no toggle: a macro line cannot test which slot a show is on.
- Left on slot 1 (the state before the job). To add or drop a show, he assigns or removes the tag in
  the show's settings; the macros need no edit.

Backup `Christmas 2026_mcp_1217_2200`. Undo groups `tc-slot-macro-40` and `tc-slot-macro-41` (closed),
one per macro. The show was saved with `ma3_save` at his `/save` the same day.

## How it was proven (on the console, his word; no timecode song was running)

| Command | Result |
| --- | --- |
| `Set Timecode Thru If Tag "backup" Property "TCSlot" 2` | answers OK, changes nothing |
| `Set Timecode 1 Thru If Tag "backup" Property "TCSlot" 2` | answers OK, changes nothing |
| `Set Timecode 1 Property "TCSlot" 2` | works |
| `Set Timecode 1 Thru 2 Property "TCSlot" 2` | works |
| `Set Timecode 1 Thru Property "TCSlot" 2 If Tag "backup"` | works: only the tagged shows change |
| the same with single quotes (`'TCSlot'`, `'backup'`) | works |
| `Macro 41`, then `Macro 40` | tagged 1-15 to slot 2 and back; 23 and 36-40 stayed on slot 1 |

Lessons:

- **`If Tag` goes at the end of a `Set ... Property` command.** In front of `Property` the console
  answers OK and does nothing. "OK" is not proof; read back.
- `TCSLOT` reads and writes as a number (1, 2); 0 is `<Selected>` in MA's own test (not tried).
  `FRAMEREADOUT` follows by itself (`S2<30 fps>`); the offset is kept.
- Single quotes are quotes on the console's command line, so a command with names fits inside a
  double-quoted `Command` property.
- **A macro by command with no `Store` and no `cd`:** `Copy Macro <one-line donor> At Macro <n>`,
  `Set Macro <n>.1 Property "Command" "<command>"`, `Label Macro <n> "<name>"`. Donor here: Macro 90
  `Align Off`, harmless if the second step had failed.

Not tested: switching a show while its timecode is running; the macros with no show tagged.
