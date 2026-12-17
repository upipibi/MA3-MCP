# How Aaron programs the grandMA3

What his show files show about the way he builds and runs the console. Read with
`CONVENTIONS.md` (where things live) before any job that creates or shapes content for him.
Sources so far: `Christmas 2026` as read live 2026-11-03, `Christmas 2025 (no audio)` and
`Weekend Experience Easter 2026` read 2026-11-04 (per-show reports in `docs/research/shows/`, local only: not in the public repo). Grows with each show.

## The two kinds of show

- **Weekend services.** One sequence per song, run by hand from the song row of a dated page.
  Cues follow the song form; fades are 2 s or 4 s; the operator presses Go on the downbeat.
- **Christmas production.** One sequence per song plus a `(Key)` twin, every song also a
  **Timecode** show (one per song, numbered in run order) that fires `Go+` events into the song
  sequence and into effect sequences (strobes, ladders, Portman duck) to the frame at 30 fps.
  Fades in production songs run from 0 (snaps on hits, strobes, raps) to 15 s (outros).

## Cues

- **Numbering.** Whole numbers from 1 in song order. A decimal cue (`12.2`, `12.4`) is a cue
  Aaron inserted later between two cues he had already programmed; he usually renumbers the
  song back to whole numbers afterward, not always (Aaron, 2026-11-04).
  Cue 1 is always `Start - <title>` (production: `Start - <nickname>` such as `Start - Drummer
  BOI`). Cue 2 is usually `-> Follows`, a Follow-triggered step that finishes the start look.
- **Names are the song form,** not the look: `Intro`, `Verse 1`, `Pre Chorus`, `Chorus`,
  `Interlude`, `Turnaround`, `Bridge`, `Build`, `Vamp`, `Tag`, `Refrain`, `Post Chorus`,
  `Instrumental`, `Breakdown`, `Outro`, `Ending` / `End` / `Blackout`. Two things happening at
  once are joined with a slash: `Chorus / All In`, `Bridge / Hits`, `Verse 3 / Breakdown`,
  `Chorus / Key Change Up`, `Ending / STROBE`. Parenthesised names are operator notes on a
  musical moment: `(Build)`, `(STOP)`, `(Hold)`, `(STROBE)`, `(Drums In)`, `(Flip 1)`,
  `(Continues)`. Production cues may name a person (`Ish`, `Margot`, `Dancers Move Center`) or
  a lyric (`''its only just begun''`, `KILL EM #`). Humor is allowed (`ENDING Cuz Aarons
  LAZZYYYYY`, `CAROL THESE BOI`).
- **Triggers.** Go for almost everything (480 of 558 cues in the 2025 production file, 1092 of
  1222 in Easter 2026), Follow for the `-> Follows` steps and chained hits, Time rarely.
- **Vocabulary is stable across years.** Easter 2026's top names: Verse, Chorus, -> Follows,
  Bridge, Intro, Refrain, Interlude, Ending/End, Pre Chorus, Tag, All In, Build, Outro, Vamp,
  Instrumental, Hits, with `(Hold)`, `(HIT)`, `(Hit 1)`, `(Vox)`, `(Strobe)` as moment notes.
- **Timing.** Set per cue in the cue's part 0: in fade only, delays 0, out fade/delay left at
  `CueTiming`. Weekend songs alternate 4 s (Start, Verse, Chorus, Hits, Ending) and 2 s (Pre
  Chorus, Interlude, Bridge, Build, Vamp, Outro). Production songs: 0 on hits/strobes/raps, 0.5
  on verses, 4–8 on builds and interludes, 15 on an outro. Key sequences: 0.5–3 s with out
  delays (1 s, 8 s) so one singer's key holds while the next fades up. MIB Early on key cues.
- **Sequence settings** are console defaults: Tracking on, Auto Stop on, LTP, Restart First
  Cue, Wrap Around, Soft LTP, Off When Overridden, Release First Cue, executor time on.
  Appearance set only on some (Key twins Orange 3, Drummer Boy Blank 71).
- **Hard values, not recipes.** Songs are reused for the life of a stage design and deleted
  at a stage flip (see CONVENTIONS).

## What is inside a cue (from exports of Greatest Show, A New Song, Walk In, Easter 2026)

- **Key light is a preset recall, every cue.** The 7–8 Fuze Profile follow spots take every
  attribute from `Preset 21.700 Worship` in almost every cue (3,223 references in one song).
  The preset itself holds hard values per unit: pan 40–135, tilt 54–68, zoom 16–20, frost 100,
  CTC 0–18, dimmer 0–100 with some units parked at 0.
- **Moving-light position, focus and zoom come from presets; colour is typed in.** Eras
  reference `Era Home` / `Era Out 2` / `Era Full` for Pan, Tilt, Focus, Zoom and often Dimmer,
  while their RGB sits as absolute numbers (R 97–100, G 67–98, B 43–98: warm amber to white).
  R1 washes do the same with `R1 Home` / `R1 Out 2` / `R1 Full`. When he does type a
  position, it is a fan: Pan -32 to +32 across 12 units, Tilt in a 10-degree spread.
- **Panels and pixels are absolute colour plus a dimmer level.** The 48 Q40 panels carry one
  RGBW colour per look (R 100, G 70, B 0, W 83 = amber; R 0, G 45, B 100, W 12 = blue walk-in)
  and a dimmer that steps between 4.7 (hold), 17–25 (verse), 100 (chorus, hit). Infinibars
  (192 cells) and P1 Minis (84–90 cells) run 2–4 step colour and dimmer phasers in choruses and
  sit at a static colour in verses.
- **Conventional dimmers are the dynamic bed.** The 15 house/stage dimmers move every cue:
  10 as the floor, 30–45 in verses and holds, 60–80 on hits, 2–3 step dimmer phasers in builds.
- **Effects come from the Phaser pool, not typed:** `Dim Sinus#2` and `Snap On#2` on dimmers
  for chases and hits (Snap On with 3, 5 or 9 steps depending on fixture count), `Circle` as a
  relative pan/tilt phaser on the Eras during holds. Nothing else is animated.
- **Hits are a one-cue burst:** Q40 and Era dimmers to 100 on `Snap On#2`, house dimmers 60,
  fade 0; the `(Strobe)` cue adds Shutter1 16 on the Eras. The `(Vox)` cues knock the key and
  Eras back with 0.2 s fades and use `Release` on attributes so tracking stops.
- **Fade curves:** SCurve everywhere except `Fast+` on a verse snap.
- **Start cues are full-stage states** (every family present, 2–6 s fade); later cues touch
  only what changes. Tracking does the rest, which is why `-> Follows` cues often set only
  Dimmer and a position.

## Hit sequences (production; in Christmas 2025 and Easter 2026 both)

One-cue sequences parked right after the song they serve, Purple 2 appearance, named with the
song's initials: `IRIAG HIT 1–3`, `GS HIt 1–2`, `Goodbye Hit1/2`, `I Thank Bump`, `Thats Who
Chase`. Timecode (or a finger) fires them over the running song for accents the song's own cue
list does not carry. Easter timecode runs on the internal clock (slot 255, seconds readout) and
its tracks also fire `R - Song n` and `Clear Layer n`, so video follows the same timeline.

## Key sequences (production)

`<title> (Key)` at song number + 18 (54 → 72), run on the executor one row right of the song
(song 106–110, key 111–115). Cue 1 `(KEY) Start - <title>` (note "Position zero"), then cues
named for who is lit (`Ish`, `Margot`, `Dancers`, `Taiko / Fly Drummers`, `Key Up`, `Move
Center`), last cue `Blackout` / `OUT` / `Key Up`. 2–12 cues each.

## Pages and executors

- **Weekend page** = a dated page (`Nov 8`, `Dec 7`), copied from the base, songs on the song
  row in service order. In 2025 the song row was 111–114 with Walk In / Message on 104–107; in
  late 2026 it is 106–109 (110 for a fifth) with Walk In 104, Message 105. The rest of the
  page is fixed: Clear Layers, Shuffle macros, Key group, Spot, Main House 216, R - Walk In
  218, Resolume/Transition masters 221–222, Banner Black Out 223, Portman presets 226–227,
  speed/Lowlight/Highlight masters 231–235, R - Douse 294, `@ 0` macro 298, R - Walk In /
  Message / Song 1–4 on 304–309, Clear Layers + haze 401–404.
- **Production page** (`Christmas 1–4`) = one page per act/segment: 101 the segment's
  Walk In / Welcome / Message sequence, 105 a follow-spot helper, 106–110 songs in run order,
  111–115 their Key twins, 191–194 Douse + Clear Layers, 301–305 one-shot hits (`ROTB - Era
  HIT 1–3`, `R - Welcome`), 306–310 `R - Song n`, 401–406 strobe/effect sequences also driven
  by timecode, 408–409 `Sp` sequences, 412 a key for the speaker. The last song of a page is
  repeated as the first song of the next page so he can run the transition from the last song
  into the next one and flip pages afterward, never during a transition (Aaron, 2026-11-04).
- **Executor look for songs:** two rows tall, key Off, fader Master, lower half key Select.
  Single-row utility executors: Temp for clears and Resolume one-shots, Toggle for spots /
  douse / banner, Go+ for Main House and macros, Speed1 for speed masters, Black for Resolume
  master.
- **Fixed pages:** 1 Busking Base (legacy), 2 Weekend Base (copy source), 15 Relays, 16 X Keys,
  17 Utility (every R - sequence, pager, `Sp`), 30/31 Remote 1/2 (cue lights: Back Stage,
  Speaker, Usher / Doors, FOH Call, Lighting Call). A `Follow Testing` scratch page may exist.

## Groups

- Hundreds by family: 1xx Era, 2xx R1 / screens, 3xx Fuze + audience, 4xx Portman, 5xx Q40
  (band/bell sections), 6xx Infinibars (2025) / Tornado (2026), 7xx Key, 8xx LED (ladders,
  platforms, blinders, tutu, crop), 9xx Resolume fixtures + catwalk/house, 10xx house, 1100
  relays, 22xx Resolume layer/song/clear groups, 23xx single-fixture groups.
- The master group of a family sits on the hundred (`100 Era`, `200 Stage R1`, `400 Portman
  Dimmer`, `800 Ladders`, `1000 Main House`), Red 1 appearance on the two moving-light
  masters. Sub-groups follow: halves (`Half Era`, `Half R1`), sections (`Band Sections`,
  `Bell Sections`, `Ring Sections`), directions (`Left -> Right`, `Center -> OUT`, `Inside ->
  Outside`), mapped/grid variants for pixel work (`Infinibars Mapped` 96 wide, `Ladders
  Mapped` 12 × 50, `Platforms Mapped` 8 × 34, `Ladders Vertical`), and one group per ladder
  (`Ladder 1–12`). Grid order inside a group is deliberate (fan-outs run x across the rig).
- Resolume is driven as fixtures: groups `2201 Resolume Master`, `2202 Transition Master`,
  `2208 Resolume Side to Side`, `2222–2237 Song 1–16`, `2252–2258 Sp1–7`, `2270–2273 Walk In /
  Welcome / Message / Douse`, `2279–2289 Banner Black Out, Clear Layer 1–5, Layer 3–5 Master`.

## Presets

- One global pool (`Preset 21 Presets`) numbered like the groups: 1xx Era, 2xx R1, 3xx
  audience/screen/R2, 4xx Portman, 5xx people and positions for a production (`Margot`, `Ish`,
  `Dancers`, `Drummers`), 6xx specials, 7xx key light (`Worship`, `Message`, `<date> Key`,
  `Band`, `Key Home CMY/CTC`).
- Each moving-light family gets the same ladder: `Home`, `Full`, `Tight`, `Mid`, `Wide`,
  `Out 1–3`, plus a stage-position preset (`Era Half Stage`, `R1 House Stage`). Colour-coded:
  Home Red 3, Full Orange 3, zooms Blue 2, Outs Green 2.
- `Preset 22 Phaser`: generic dim/snap/circle/tilt phasers 100–107, per-family phasers 200+.
- `Preset 25 Busking`: house levels 1–4 (100/50/15/0 %), blinder levels 10–12, Portman shapes
  20–23 (`X`, `Y`, `I`, `-`). These sit on executors (226–227) for live use.

## Macros

- Rig state: `RELAYS ON/OFF` park Group 1100 at 100/0; `Everything Off` = Off RunningSequence
  + Off Running Timecode.
- Programmer keys on executors: `@ 0`, `Store`, `Clear`, `Undo` (Oops), `Delete`.
- Busking helpers: `Load Home / Zoom Wide / Dimmer Sin / Tilt Sin` load matching cues in the
  Era (5xx) and R1 (6xx) effect sequences together; `Busking Off` offs 500–960 by tens;
  `Stop Phasers` loads Cue 100 (the STOMP cue) of each phaser sequence.
- `Shuffle 1–4` = MAtricks 16–19 (XSHUFFLE 1..4 only). `R1 Mirror` MAtricks = XGROUP 2,
  XWINGS 2.
- Cue lights: `Speaker Cue 1/2`, `Back Stage Cue 1/2`, `Ushers Off / Cue 2 / Cue 3` = Goto on
  the Remote page sequences.

## Effect / busking sequences (171–1009 range)

House looks 171–174 (Appearance Orange 1), `Walk In` 177, `Message` 178 (first cue is a
preset stack `[Message/Era Half Stage/R1 House Stage]`), Resolume control `R - ...` 204–252,
remote/cue-light 306–310, sizing helpers 312–321 (`100`…`600`, `Net`, `Tutu`, `Upper`). Phaser
"menus" per family: 501–507 Era (Position, Gobo / Focus, Zoom, Dim, Tilt / Pan), 600–603 R1,
700/702 Q40, 800–802 Portman, 950 Color. Each menu's cues are named looks (`Era Home`, `Gobo
Lines`, `Shuffled Dimmer`, `R1 Dimmer Shuffle`) and the last cue is the `STOMP` / `STOP`.

## Visual language

- Appearances: one 3-shade palette (`<Colour> 1/2/3` for Blue, Green, Purple, Red, Orange,
  Yellow; 18 White, 70 Grey, 71 Blank). Red = masters, Green = Resolume, Orange = house /
  key, Blue = zoom presets.
- Views: Playback, Busking, Groups, Fixtures, Spot, Timecode Editor, Video, Resolume, Masters,
  Color, Layouts, 3D, plus `Sequence Library A/B/C` for the song pools. Layouts: Portmans,
  House Dimmers, Boxes, Key, Extras. Worlds: Full, Cue Lights.

## Naming

Title Case song names copied from Planning Center (the console strips commas). Short labels
elsewhere (`Sp 1`, `R - Song 3`, `Clear Layer 2`, `Q40 Dim`). `R - ` prefix = Resolume
control. `(Key)` suffix = key-light twin. Nicknames and jokes are fine in cue names; object
names stay clean.

## Christmas 2026 as of 2026-11-14 (live read while Aaron programs)

131 sequences. What changed since the 2026-11-03 read, and what it adds to the rules above:

- **Weekend songs are built first.** The four songs on page `Nov 8` (1 One True God, 2 Highest
  Praise, 3 I Speak Jesus, 5 Goodness Of God) have 18-23 cues each; the later weekend songs (6-13)
  and all 15 Christmas songs (54-68) and their key twins (72-86) are still one-cue placeholders.
- **Fades widen beyond 2/4 s:** 3 s now appears (`(Continues)`, `Verse 3 / Drums In`,
  `Bridge / Build`, `Chorus / All In`), and long fades mark the big moments: 8 s
  `Vamp / Chorus / Breakdown`, 12 s `Vamp / Build`, 6 s `End`. Still in fade only; delays 0,
  out fade/delay left at `CueTiming`, one part per cue.
- **Cue 2 is not always the follow:** One True God starts `Start`, `All In`, then `-> Follows`.
  Highest Praise's three `-> Follows` cues (2, 13, 18) are set to **Go**, not Follow, so they
  wait for a press. Aaron (2026-11-14): they "should actually be follow cues"; a slip, but **not
  to be fixed unless he asks**. The name `-> Follows` comes from Hog, where that is how follow
  cues are named (Aaron).
- **New names:** `Worship Freely`, `Big Ending`, `Chorus / Softly`, `Vamp / Build`,
  `Breakdown / Chorus`, a lowercase `interlude`.
- **Production page, 2026 layout** (page 8 `Christmas 1`, read live): 106 the segment's opener
  (`Walk In#2`), 107-110 songs in run order, 112-115 their key twins (song + 5 executors, one
  gap at 111), all two rows tall with key Off and the lower half Select; 191-194 Clear Layer
  1-3 and Clear Banner (Temp); 196-198 Shuffle 2-4 macros (Go+); **201-205 `Spot`, `Spot 2` ...
  `Spot 5`** (sequences 182-186; Spot and Spot 2 Toggle, 3-5 Temp); 216 Main House (Go+), 218
  and 306 R - Walk In (Temp), 221 Resolume Master (Black), 222 Transition Master, 223 Banner
  Black Out, 225 Key group, 226-227 Portman presets, 231-233 speed masters (Speed1), 234-235
  Lowlight / Highlight (Toggle), 294 R - Douse, 298 `@ 0`. This replaces the 2025 production
  layout (101 opener, 106-110 songs, 111-115 keys).
- **Production copies carry `#2`:** `Walk In#2` (179) and `Message#2` (180) are the Christmas
  versions of the weekend `Walk In` (176) and `Message` (178); `Welcome` (177) is new for 2026.
  Key twins are named `<title> (key)` in lowercase this year.
- Spot 3-5 were copied from Spot 2: their one cue is still named `Spot 2`.

## Counted across the two old shows (study of 2026-11-21)

From the per-show reports of Christmas 2025 and Easter 2026, counted rather than sampled. Timing
rests on three songs with per-cue fades, so every timing line is thin. Working notes (local only):
`docs/research/shows/2026-11-21-programming-patterns.md`.

- **Song shape.** 20-24 cues on average (range 11-47). Cue 1 is `Start - <title>` in 55 of 56 songs.
  Per song: 3-4 Chorus, 3 Verse, 2-3 Bridge, 2-3 `-> Follows`.
- **Follow cues** are named `-> Follows` (52 of 58 in Christmas 2025, 95 of 99 in Easter). A Time
  trigger appears on 10 cues, nearly all `-> Follows`: a follow step that advances itself.
- **Cue 2.** `-> Follows` in 10 of 10 Christmas 2025 weekend songs; in Easter 19 of 32, with a
  separate `Intro` as cue 2 in 12 of 32. The Intro cue is the newer habit.
- **Decimal cues are rare:** 19 across all songs, mostly an `x.2` copy of `-> Follows` in a
  production song.
- **Weekend fades are 4 s and 2 s only** (old weekend songs): 4 on Start, All In, Verse 1, Chorus,
  Bridge / Hits, Ending; 2 on `-> Follows`, Pre Chorus, Interlude, Bridge repeats, Build, Vamp, Outro.
  Fades sit in the in-fade only; out fade and delays are left at cue timing.
- **Production fades are wider:** 0 on Rap, STROBE, `(Continues)`, Blackout; 0.5 on verses and
  drumline; 4-6 on `(Build)`; 8 on Interlude; 15 on Outro. A `(Hit)` is not always 0: Easter's
  Greatest Show fades its hits in 2.5 s and uses nine different fade values.
- **A last `-> Follows` set to Go instead of Follow** has happened before (Easter sequence 38 cue 32,
  the same slip as Highest Praise in 2026). Report it, do not fix it.
- **Only the service's songs get an executor** (Easter: 58 song sequences, 4 on the page), always one
  wide and two tall, key Off, fader Master. Christmas 2025 put 47 of 48 on pages.
- **A production key twin** sits five executors right of its song (107 and 112) and 18 sequence
  numbers up.
- **Macros:** 7 of 28 are on an executor (1-4, 55-57); the busking macros are on no page.
- **Presets in cues:** `Worship` is about 85 % of preset references in the exported songs; position
  comes from `Era Home`, `Era Out 2`, `R1 Home`, `Screen Position`; phasers seen are `Dim Sinus#2`,
  `Snap On#2` and a relative `Circle`.
- **A new fixture family** gets its hundred, a master group, Top / Bottom, Sections, `Sections ->` and
  `Grouped ->` (Q40 Soft Box, 500-507). Fixture IDs are re-based when the rig changes (Era 1101 to
  701); group numbers are not.
- Not answerable from these reports: which groups are used inside cues, Easter's executor tables,
  what fader value `35` on the Go+ executors means.

## How a song is built on the Christmas 2026 rig (read from all ten finished songs, 2026-11-21)

Source: full exports of Sequences 1, 2, 3, 5, 6, 7, 8, 9, 14, 15, every cue, with tracking applied
(`tools/song_looks.py`, `tools/song_vocab.py`; working files local in
`docs/research/shows/christmas-2026-study/`). Aaron's instruction for using it: "apply the why behind
the past shows, not hard values", because fixtures move between shows; positions and levels come from
the current show only.

**The shape of a song**

- A song is a **small vocabulary of looks, not a look per cue**: 8 to 12 distinct looks across 17 to
  32 cues. About half of all cues store nothing (104 of 229): they are the song's road map, and the
  look holds through them. `Intro` (10 of 10), `Chorus 2` (8 of 8), `Pre Chorus`, `Tag`, `Big Ending`,
  `Instrumental` and `Hits` are always holds here; a second `Verse` or `Chorus` usually is.
- **Cue 1 `Start - <title>` stores the whole rig**: every family, with the song's colours, positions
  and zoom, at a quiet level. It is the base every later cue tracks from.
- **Cue 2 `-> Follows` (Follow, 4 s) opens the picture**: it brings the ERA beams up (to their
  `Curtain Home` level, to full, or into a dimmer phaser), sometimes with the PAR breathing phaser.
- **Energy is carried by level and by dimmer phasers, almost never by colour or position.** Going
  up (`Chorus`, `All In`, `Drums In`, `Build`): the PARs rise (to 28-87 %), the ERA and Q40 dimmers
  go into phasers, the R1s into a dimmer phaser. Going down (`Breakdown`, `Verse`, `Softly`): PARs to
  0-10 %, ERAs to 0, phasers replaced by static levels.
- A big cue is often followed by its own `-> Follows`: the hit lands, then the follow settles it into
  the breathing phaser (PARs 5-20 % or 0-20 %).
- **The song ends where it began**: `Ending` / `End` stores the full rig again, close to the Start look.

**Colour**

- **One palette per song, set in cue 1, and it does not change** (one exception: an ERA colour shift
  into the last chorus of Goodness Of God). Colours are hard RGB values, not colour presets.
- Palettes used: all blue and cyan (One True God), amber and orange with red accents (Highest Praise,
  Be Glad, Stand In Your Love), all white (I Speak Jesus), red with white (Goodness Of God), cyan with
  purple (Weight of Glory). Inside a palette each family takes its own shade: Tornado rings and yokes
  two neighbouring shades, Infinibars the deepest one, Q40 the lightest with white mixed in.
- Key light (Fuze Profiles and Fuze Washes) is always the `Worship` preset; the washes take the
  song's colour, the profiles stay white.

**Fixtures and what each does**

| Family | In the Start look | What changes during the song |
| --- | --- | --- |
| Source Four PARs 611-618 (the 8-tile row) | 0-10 % | the main energy meter: static level per section, or a 2-step breathing phaser (0-20 %) |
| ERA 600 (5 of the 9 carry the song; the other 4 stay at 0) | dimmer 0, coloured, positioned | up in `-> Follows`; dimmer phaser (0-100 or 38-100) on choruses; tilt move on builds |
| Q40 panels (16 + 4) | static, or already in a slow phaser | dimmer phaser 100-0 for choruses, static 100 for verses and breakdowns |
| R1 washes on the screen (8) | `Screen Position` preset | never change |
| R1 washes on stage (6) | `Curtain Home` or a tilt of their own | dimmer phaser on `Drums In` / verses; tilt per section in some songs |
| Tornado bars (12; rings and yokes as pixels) | `Curtain Home`, coloured | dimmer level steps (32-90 %), dimmer phaser on `All In`; pan / tilt or zoom phaser in up-tempo songs |
| Infinibars | on, 50-100 % | nothing |

**Position: where and when**

- Pan does not move: ERA pan 0, stage R1 pan -88, in every song. **Movement is tilt only.**
- Each song has a home tilt, set in cue 1 (ERA -32 for a low look; -61 to -87 for beams in the air).
- Tilt moves at the song's lift: `Build`, `Vamp / Build`, `Drums In`, sometimes `All In` (ERA to -78
  ..-89, stage R1 to -77..-98), and returns home at the next `Breakdown` or at `End`. Three or four
  position events per song at most; five of ten songs move the ERAs once or not at all.
- Tornado and R1 position phasers (two steps, tilt only) appear in the two up-tempo songs (Praise,
  Be Glad), on `Refrain`, `Chorus` and `All In`, and stop in verses.

**Phasers**

- Nearly all are **dimmer phasers, two steps, slow** (7.5, 15 or 30 BPM; Q40 once at 120), with every
  fixture at its own phase so the family moves as a wave. No speed master is assigned. ERA and R1
  dimmer phasers use full acceleration and deceleration (soft swells); Q40 and PAR ones do not.
- Value pairs: PARs 0-20 or 5-20 (to 0-67 at a peak), ERA 0-100 or 38-100, Q40 100-0, Tornado 0-90,
  R1 0-100 or 0-35. A 3-step PAR phaser (0-40-0) marks a build.
- Speed does not follow the song's tempo.

**Timing and triggers**

- 210 of 229 cues are Go; the 19 Follow cues are all `-> Follows`.
- Fades: `Start` 4 s (10 of 10), `Intro` 2 s (10 of 10), `Pre Chorus`, `Tag`, `Chorus 2`, `Big Ending`
  2 s, `-> Follows` 4 s (17 of 22), `Verse` and `Chorus` 2 or 4 s, `Build` 2 s with a long one (12 s)
  where the build is slow, `End` 4 to 6 s. 3 s and 5 s appear in the two newest songs.

**What the names say (his own energy map)**

`Breakdown`, `Softly` = down. `Drums In`, `Bass` = first lift. `Build`, `Slowly Build`, `Vamp / Build`
= rising, often with the tilt move. `All In`, `Hits` = the peak. `(hold)` cues named for plain
sections keep the band and operator in step. He names the cue for what the band does, so an old cue
list of the same song carries the energy map of that song even though its values do not carry over.

## What he changed in the songs the MCP programmed (read 2026-11-29)

The four Nov 29 songs (Sequences 10-13) were built 2026-11-21 as status copies of his own cues
(`docs/jobs/2026-11-21-nov29-songs/`). He edited them during the week; Aaron, 2026-11-29: "I made changes
to the songs you programmed, learn from those changes". Compared with `tools/song_diff.py` (my build
against a fresh export). **Read so far:** every value of Thank The Lord; cue lists, fades and triggers
of all four. The values of Sequences 11-13 are not read yet (the console could not answer a 10 MB
export; `docs/GAPS.md` row 47), so the rules below about looks rest on one song.

**The cue list follows the band, pass by pass**

- **One cue per item of the Planning Center sequence, every pass.** I had folded repeats (King of
  Kings: two `Vamp` cues for PCO's `Vamp x4`). He made it four vamps, two bridges, two tags, five
  refrains: exactly PCO's list. Do not merge repeats, even when the look does not change.
- **Repeats are added as decimal cues behind the first pass** (`20`, `20.2`, `20.4`, `20.6` for the
  four vamps; `23.2`, `25.2`, `31.2`), which is his sub-step numbering from older shows. When a list
  is rebuilt from scratch he numbers it whole (Manger to the Cross, 1-24).
- **He adds what the band plays and PCO does not list.** Manger to the Cross went from 18 to 24 cues:
  a `Turnaround` after each of the first two verses, a second `Instrumental`, `Bridge 1` four times
  (the last named `Bridge 1 / Last Time`), `Bridge 2` twice, a `Vamp` before the last chorus. PCO has
  `B1 x2, B2 x2` and no turnarounds. That knowledge comes from rehearsal: expect it, leave room.
- **Energy words only where he knows the band does it.** In the half of King of Kings where I
  invented the arc (`Vamp / Build`, `Bridge / All In`, `Tag / Breakdown`, `Refrain / Angels`,
  `Refrain / All In`) he renamed every cue to the plain section name. A word like `All In` in a cue
  name is a statement about the band; without an earlier cue list of his, name the section only.
- **`-> Follows` is not a fixture of every song.** He deleted cue 2 `-> Follows` of Thank The Lord
  (the ERAs now stay dark through the intro and first come up at the first chorus) and the
  `-> Follows` after `Verse 4 / All In` in King of Kings. He kept it in the other places. A follow cue
  is there for a reason in that song (a second move after the first lands), not by habit.

**Fades he changed**

- `Build` in King of Kings 2 s to 4 s; `Chorus / Breakdown` in Manger 4 s to 6 s (a breakdown settles
  slowly); `Pre Chorus` and the second `Verse` in Manger 2 s to 4 s; the 12 s `Bridge 2 / Build` in
  Manger is gone with the build itself (2 s). This Is Our God: no timing change at all.

**Looks (Thank The Lord; 201 BPM, built from `Praise`)**

- **Most of it stood.** 10 of 24 cues are untouched, and in the others he changed one family at a
  time. The donor-copy method gives a usable base; his edits are trims, not a rebuild.
- **`Start` stores the whole rig clean, with nothing moving.** My cue 1 carried Praise's Tornado tilt
  phaser and dimmer phaser into the start, and stored only the 12 Tornado bars Praise had touched. He
  stored all 24 bars in full (every level: bar, both arrays, yokes, pixels), at `Curtain Home`, array
  dimmers at 0. He did the same at the last `Chorus / Hits`. A status copy holds only what its source
  song touched: after copying, check each family is stored whole in cue 1.
- **The stage PARs (611-618) are not a default part of a chorus.** The copied look held them at 51 %.
  He took them to 0 at the first `Chorus / Hits` and at the build, and made them a slow two-step pulse
  (27-0, each PAR at its own phase) at the second `Chorus / Hits`: the same section comes back bigger
  the second time.
- **Repeated sections alternate instead of holding.** My `Bridge 2` and second `Bridge 1` were empty
  holds. He stored the stage R1s solid at 100 in `Bridge 2` and back on their dimmer phaser in
  `Bridge 1`: a small change on each pass, one family, nothing else.
- **A build is a phaser that grows, not a level.** At `Bridge 2 / Build` the ERAs went from static 100
  to the three-step dimmer phaser (the build marker already noted above for PARs), and the R1 move I
  had copied in was removed so their position tracks: no position change at this build.
- **`Kick` did not mean ERAs.** At `Bridge 1 / Kick` he switched the ERA four-step pulse off (0).
- **Phaser travel is trimmed to the room.** The Tornado tilt phaser at `All In` and the last chorus
  went from -26..-55 to -26..-42: same phaser, shorter swing.
- He also refocused the key light (preset `Worship`: six Fuze Profile tilts by up to 3 degrees). That
  is the preset, not a cue edit; every song follows it. The diff tool reports preset edits apart.

**For the next song I program**

1. Cue list = PCO sequence, one cue per pass, no merging; plain section names unless his own earlier
   cue list of that song gives the energy word.
2. Cue 1 stores every family whole and still; movement and phasers start where the song lifts.
3. No `-> Follows` unless the look needs a second step right after a cue.
4. Repeats of a section get a one-family alternation, not an empty hold, when the section is big
   (bridge, chorus); verses and turnarounds stay holds.
5. Builds: three-step dimmer phaser on the family that carries the build; positions hold.
6. Leave the stage PARs out of a look unless the cue is a peak, and bring them in as a pulse.

