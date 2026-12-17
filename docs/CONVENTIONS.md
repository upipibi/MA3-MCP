# Showfile conventions

How Aaron's grandMA3 light showfile is organized. Every model reads this before a
housekeeping job; a job's own instructions override it for that job only. Written
2026-11-03 from Aaron's answers and a read of the live show (sequences, pages, groups); updated
the same day after the stage-flip job (`docs/jobs/2026-11-03-stage-flip.md`).

## Sequences

**Songs live in 1–89.** Each song is one sequence named exactly as the song title in
Planning Center (Title Case as PCO has it, e.g. `Thank The Lord`, `Gratitude + Great Are
You Lord`). New songs take the next free number from 1 upward; a song that returns in a
later weekend keeps its number. Three or four new songs arrive most weeks.

Inside 1–89 there are also a few non-song helpers Aaron keeps there (`Message Key`,
`Worship Key`, a `Sequence 18` placeholder). Never treat "numbered under 90" as "is a
song": a song has many cues (15–35) whose first cue is `Start - <title>`; a helper has one.

**Everything that is not a song lives in 171–322**: house looks (`Main House`, `Aux
House`, `Stage Wash`, `Tech Booth`), `Walk In`, `Message`, `Spot`, haze, Resolume control
sequences (`R - ...`, including `R - Song 1..15`), clear layers, banner, spot pages,
remote/call sequences (306–310) and sizing helpers. **Never delete or renumber anything
in 171–322.**

Aaron switches between two views that act as two sequence pools (songs, everything else).

**Not every item Planning Center types as a song gets a sequence.** A song that plays under a moment
on stage runs on that moment's look: The Blessing during child blessings uses the existing `Message`
look (Aaron, 2026-12-03). Before making a sequence for a short song (about a minute, no arrangement),
read the plan item before it; if it is a moment like that, leave the song off the page and say so.

**Cues are Aaron's, unless he asks.** He asked once: the four Nov 29 songs (Sequences 10-13) were
programmed by the MCP on 2026-11-21 from his own cues (`docs/jobs/2026-11-21-nov29-songs/`). Without
such an ask a job never creates, edits or deletes cues; it creates empty song
sequences and Aaron programs them. `Store Sequence <n> "<title>"` takes whatever is in his
programmer, which the plugin cannot read: while he may be programming, copy an untouched empty
sequence instead (`Copy Sequence <empty> At Sequence <n>`, then `Label Sequence <n> "<title>"`;
proven 2026-11-21, `docs/jobs/2026-11-21-nov-22-weekend.md`). For reference, his
layout is whole-number cues (`1 Start - <title>`, `2 -> Follows`, `3 Verse 1`, ... `Chorus /
Hits`, `Bridge`, `Tag`, `Ending`) with decimal sub-steps (`12.2`, `12.4`) between sections.
The tools report cue numbers in the console's internal thousandths: `1000` is Cue 1, `12200`
is Cue 12.2; the address is `Sequence <n> Cue 1`, never `Cue 1000`. The full style guide is
`docs/PROGRAMMING-STYLE.md`.

**Songs are deleted only after a stage flip, never because they are old.** The songs are
programmed with hard values, not recipes, so they stay valid for the whole life of a
stage design and are reused whenever a song comes back. When the stage design changes,
Aaron asks for the song pool to be cleared; until he says "stage flip" or "new stage
design", a job never deletes a song, and "remove old songs" in a weekly job means
nothing more than unassigning them from the new page. At a stage flip, list every song
with name, cue count and the pages it sits on, and wait for a go before deleting.

## Timecode

One timecode show per song, at the **same pool number and name as the song sequence** (`Timecode 54
Rocking Around the Christmas Tree` drives `Sequence 54`). Built 2026-11-05 for songs 1-13 and 54-68.
Each has one track targeting the song sequence; events are Aaron's. A new song that needs timecode
gets `Store Timecode <n> "<title>"` + `Assign Sequence <n> At Timecode <n>.1.1`. The `(key)` twins
have no show of their own.

**Read 2026-12-17: he has renumbered the pool.** It holds Timecode 1-15 (the Christmas songs, offsets
2h to 16h), 23 and 36-40, all on slot 1. Read the pool fresh; do not trust the numbers above.

**Slot switch (2026-12-17).** Shows he tags `backup` (Tag 1; Timecode 1-15 that day) move together:
`Macro 40` `TC Slot 1` and `Macro 41` `TC Slot 2`. The tag is his to assign; this is the one place
the show uses a tag. Record: `docs/jobs/2026-12-17-tc-slot-macros.md`.

## Pages and executors

*Page numbers moved since this section was written: read 2026-11-05, `Weekend Base` is Page 1,
`Nov 8`..`Dec 13` are Pages 2-7 and `Christmas 1`..`Christmas 5` are Pages 8-12. Read the pages
fresh before any page job; the numbers below are the older layout.*


**One page per weekend**, named by date as `Nov 8`, `Nov 15`, `Nov 22`, `Nov 29` (month
abbreviation, day, no year). Pages 4–7 are the current run (the November weekends).

A new weekend page is a **copy of `Weekend Base` (Page 2)**, rebuilt 2026-11-03 from the last
September page and current since then (`Busking Base`, Page 1, is deprecated and empty). So:
`Copy Page 2 At Page <next free>`, `Label Page <n> "<Mon d>"`, then `Assign Sequence <s> At
Page <n>.106` ... `.109` (`.110` for a fifth song). A freshly assigned executor gets the
console defaults (height 1, key Temp): set `HEIGHT` 2 and `KEYPRESS` Off with `ma3_set`, and
on its lower half (`Page <n>.2xx`) set `KEYPRESS` Select and `FADER` Master, which is how
Aaron's song buttons behave. When a layout change lands on a weekend page, put it on Weekend
Base too, so the next copy carries it.

Executor layout on a weekend page (executors are two rows tall: the 2xx executor under
each 1xx one is the lower half of the same button, so assign only to the 1xx row):

| Executor | Holds | Source |
| --- | --- | --- |
| 104 | Walk In | Sequence 177 |
| 105 | Message | Sequence 178 |
| 106–109 | the weekend's songs, in service order | song sequences |
| 191–194 | Clear Layer 1–3, Clear Banner | 205–208 |
| 196–198 | Shuffle 2–4 | Macros 55–57 |
| 201 | Key | Group 700 |
| 202–203 | Spot, Spot 2 | 183, 184 |
| 409 | Sp 1 | 221 |
| 216 | Main House | 171 |
| 218 | R - Walk In | 215 |
| 221–227 | Resolume/Transition masters, Banner Black Out, Key, Portman presets | groups, 220, presets |
| 231–235 | masters (Era Dim/Pos, R1 Dim, Lowlight, Highlight) | Masters |
| 294, 298 | R - Douse, @ 0 | 214, Macro 4 |
| 304–309 | R - Walk In, R - Message, R - Song 1–4 | 215, 217, 238–241 |
| 401–404 | Clear Layer 1–3, Right DF 50 Haze | 205–207, 186 |

A fifth song goes on 110 (unused today); more than that is a question for Aaron.

**Pages that are never touched by a job:** 15 `Relays`, 16 `X Keys`, 17 `Utility`,
30/31 `Remote 1/2`, and 1 (`Busking Base`). Page 2 (`Weekend Base`) changes only when Aaron
asks for a base update.

## Groups

Number ranges by fixture family, **as read 2026-12-01** (Aaron renumbered the pool after 2026-11-19;
read the pool fresh before any group job): 100 Era (102 Bottom, 103 Top), 200 Stage R1 / 202 Screens,
300 Fuze (302 Fuze Key, 304 Center Down, 305 Stage Down), 400 Portman (402 Color Master, 403 Color
Sections) and 405 Q40s, **500 Tornado** (502 Rings, 503 Ring Sections, 505 Yokes, 506 Yoke Sections,
507 beams, 510 Yoke Sections Middle), 608 Yoke Sections Odd / 609 Yoke Sections Even (they stay in
the 600s: Aaron, 2026-12-01, "I have them where I want them"), 700 Ladder LEDs (since 2026-12-01 a map of the real ramp and platform: 730 LEDs, X house left to right, ramp as a half circle at the top, platform in front, legs as columns with LED 1 at the floor) with the platform place groups 701-710, 800 LED (802 Dimmers,
804 InfiniBars, 808 LED Crop, 809 Tutu, 811-822 Ladder 1-12), 900 Resolume fixtures (900, 902), 904
Key, 905 All Key, 909 Work, 910-912 catwalk/house, 1000 house (1000 Main House, 1001 Lower, 1002 Upper,
1003 Side, 1004 Back Wall, 1005 Rear Upper Balcony, 1006 Stairs, 1007 Stage Wash, 1008 Haze), 1100
Relays (1102 Lobby), 2200+ Resolume layer/song groups. New groups for a fixture family go in that
family's hundred, next free number; instance groups follow the existing pattern (`Rings`, `Ring
Sections`, `Yokes`, `Ladder n`).

## Key light (Fuze Profiles)

Eight Fuze Profiles, fixtures 1811–1818, type `### Fuze Profile Follow`, mode `4 Extended` (59
channels), inside grouping fixture 1800 `Key / Wash`. **Physical order, stage left to right as
Aaron gave it 2026-11-04: 1812, 1813, 1816, 1818, 1815, 1814, 1817, 1811.** Use this order for
any fan, selection order or new key group. All eight are on universe 31: 1812 at 31.001, 1811
31.060, 1813 31.119, 1814 31.178, 1815 31.237, 1816 31.296, 1817 31.355, and 1818 at 31.414
(Aaron moved it from 21.001 on 2026-11-04; read back 2026-11-05). The key groups are Group 904 `Key` (all eight) and Group 905 `All Key` (14: the eight plus six Fuze
Washes), as read 2026-12-01; before the renumbering they were 700 and 702.

## Layouts

Aaron is fitting Layout 1 into the default layout area: the 1920 x 1080 canvas centred on the
origin (x -960..960, y -540..540). Family boxes tile it from the top-left (`Infini Bars`, `Tornado`).
To make a block fit, scale positions and sizes together about its top-left corner.
**Layout cells are 10 units or more.** Smaller ones do not draw in the Layout window on his screens (2026-12-01: the
ladder pixels at 6-7 units showed nothing while lit; at 10, overlapping, they show and he approved). Where space is
short, overlap 10-unit cells rather than shrink them.
By 2026-11-05 the area is tiled: `Infini Bars`, `Tornado` and `Dimmers` on the left, `Portmans` in the
middle, and `Era`, `R1`, `Q40`, `Key` stacked on the right. The layout reads as a plan view: upstage
at the top, key light at the bottom, layout left = negative patch X. When a family's old-show
arrangement does not match this year's rig, keep the old look and arrange from today's patch positions.

Layout 1 (`Portmans`) is Aaron's main selection layout; he arranges it himself and asks for help
with the dense parts. The pattern for a multi-part fixture is a 50 x 50 master tile he can tap, with
its parts drawn against it in the fixture's real shape: each Portman is two 7-cell hexes under its
master; each Tornado bar is five hollow 3 x 3 rings of 10 x 10 cells in a 30-wide column hanging below its
ring master, and five 30 x 30 yoke cells in the same kind of column below its yoke master (colour
only, names hidden, not meant to be tapped); master rows sit 200 apart, head 1 nearest the master.
The platform pixels (`Ladder LEDs` box, bottom left) are a squeezed **plan view of the real ramp and platform**
(since 2026-12-01, from his model `Christmas Curved Ramp (meters, per part).glb`): the curve (ladders 14, 9, 10,
one line from the stairs at house left up and round the back) as a half-ring frown; the platform top at house
right in front of the ramp's top end, its two strings as loops round it; the six legs (left / center / right,
front and rear, house directions, Center Left = center front) inside the platform as 10 x 5 blocks with LED 1
at the floor; ladder 11 and the skipped LEDs parked. Group 709 `Curve` runs on from the curve into the top.
The dimmer tiles are his two rows (8 below, 6 above), in a `Dimmers` box between `Era` and `R1`
(since 2026-11-21; one row in the `Key` box did not work for him: a row is an electric). Keep the
rows of a family as he laid them out when a block has to move.
Do not move or resize elements he placed unless the pattern cannot fit otherwise, and say so.

## Names

Lower key is Aaron's taste; song names copy PCO exactly, except that the console drops commas
from object names (`Joyful, Joyful (Pentatonix)` is stored as `Joyful Joyful (Pentatonix)`;
Store, Label and the NAME property all strip it). Match the style already in the
pool for everything else (`Main House`, `R - Song 1`, `Clear Layer 2`). No tags, no
appearances to mark songs or fixed items; the ranges above are the marker.

## Planning Center

Songs come from the **Sunday services** service type, the next upcoming plan. In a plan,
songs are the items PCO types as songs (item type `song`); headers, announcements,
message and media items are not songs. Service order in the plan is the executor order
106–109.

## Always

- Every job that deletes or rewrites starts with `ma3_backup` and a shown plan.
- Nothing is saved to disk by a job except through `ma3_backup` / `ma3_save`.
- A timeout proves nothing: re-read before resending a command.
- Future idea, not a job yet: build a simple song sequence from Aaron's existing
  programming. Do not attempt it unasked.
