# Dec 6 and Dec 13: songs set up, cues to program (2026-12-03)

Aaron: "I'd like you to program this weekend and next weekend." Show `Christmas 2026`, console
2.5.1.1, plugin 0.2.0-alpha.9 (imported from the stick the same morning; the console had been
answering as alpha.5), Lua off.

Status: **Dec 6 and Dec 13 DONE and VERIFIED on the console** (plugin 0.2.0-alpha.11). Dec 6:
Sequences 20-24, 92 cues, 49 stored. Dec 13: Sequences 26 and 27, 31 cues, 21 stored, plus his own
Sequence 12 for Manger to the Cross (Sequence 25 The Blessing was made and then removed: it runs on the Message look). Every stored cue equals its donor look, every hold is empty with a
2 s fade, all triggers Go; read back in full with `build.py verify`. The first set of Dec 6 cues was
lost when the console crashed on my export reads (see "The crash") and was written again. Aaron saved the show after all of it
(2026-12-03, about 12:20). Backup before the Dec 13 work: `Christmas 2026_mcp_1203_1736`. He has not run the songs.

## The Dec 6 songs as written (`build.py`)

Each stored cue is a status copy of the cue of ONE finished song of his that plays the same role;
holds are copies of an empty cue with a 2 s fade; no `-> Follows` cues. Undo groups `dec6-20` ..
`dec6-24`, one Oops each. The lifts and drops come from hearing the recording
(`tools/song_sections.py`): which section is loud, where the drums come in and go out.

| Sequence | Song | Cues | Stored / holds | Looks from | Palette | What I heard and cued |
| --- | --- | ---: | --- | --- | --- | --- |
| 20 | The First Noel (Highlands Worship) | 17 | 9 / 8 | 1 `One True God` | blue and cyan | full band from the second intro, verses a step down, choruses all in to the end |
| 21 | Repeat The Sounding Joy | 23 | 11 / 12 | 15 `Stand In Your Love` | amber and orange | drums in at verse 2, breakdown at the interlude and first bridge, all in at the second bridge, drop in the last outro; `Joy To The World` is a hold before `End` |
| 22 | Holy Forever (Christmas) | 19 | 10 / 9 | 3 `I Speak Jesus` | white | lift at the first pre chorus, drums in at verse 2, breakdown at the second pair of pre choruses, all in at the third, breakdown at the tag |
| 23 | O Come All Ye Faithful (His Name Shall Be) | 20 | 10 / 10 | 5 `Goodness Of God` | red with white | lift at the first chorus, peak at the refrains, verse 3 a breakdown, a 12 s build through the next chorus, all in at the bridge |
| 24 | Angels We Have Heard On High-Kim Walker | 13 | 9 / 4 | 8 `Abide` | warm white, peach, magenta | all in at the first interlude, verse 3 a breakdown, last two choruses the peak |

## The Dec 13 songs as written

Undo groups `dec13-25` .. `dec13-27`. Heard from the plan's recordings where there is one
(`.cache/pco/2026-12-13/`, local).

| Sequence | Song | Cues | Stored / holds | Looks from | Palette | What I heard and cued |
| --- | --- | ---: | --- | --- | --- | --- |
| 25 | The Blessing | 4 | 3 / 1 | 3 `I Speak Jesus` | white | no recording and no arrangement in the plan (two verses, 1:05): a quiet start, the beams up for verse 2 where the team sings parts, back to the start |
| 26 | Joy to the World (Unspeakable Joy) | 14 | 9 / 5 | 2 `Highest Praise` | amber and orange | full band from verse 1 and loud almost throughout; a step down in verse 3 and the vamp, all in at the last choruses, a drop in the outro. Starts from that song's still `Chorus / Breakdown` look |
| 27 | Christmas Carol Medley | 17 | 12 / 5 | 8 `Abide` | warm white, peach, magenta | five carols: up for Hark, down for the First Noel verse, all in at Noel, down for the Angels verse, the peak at Gloria, lowest at verse 4, rising again to the end. The transcript stops at 3:41, so the last third is placed from loudness alone |
| 12 | Manger to the Cross | 24 | his | his | red with white | not touched. The plan says Acoustic; the acoustic recording would not download from Planning Center (error 422, then "no attachments") |

Known limits of what is on the console:

- **Copies of whole looks only.** I cannot change one family inside a look yet (`docs/GAPS.md` P2), so
  repeats of a big section are holds where his own edits would alternate one family.
- `Holy Forever` cue 1 does not store the stage PARs, the same as `I Speak Jesus` cue 1.
- `The First Noel` starts from `One True God`'s still `Ending` look, because that song's own start moves.
- The long last stretch of `O Come All Ye Faithful` (bridge to the end, two minutes) is one look.
- Energy words are in cue names only in `Holy Forever`, where his Easter 2026 list has them at the
  same place (`Verse 2 / Drums In`, `Chorus 1 / All In`, `Tag / Breakdown`).

## The crash (2026-12-03, about 11:00)

After the first write I read the songs back with `ma3_export` on plugin alpha.9. A 7.5 MB export
answered HTTP 500; I went on with smaller answers that still loaded the whole file in the console's
Lua, and the console went down during the sixth export. The show had last been saved by the backup
before the cue writes, so the setup survived and the cues did not. Fix: plugin alpha.10 (exports read
a page at a time) and alpha.11 (the plugin collects its own garbage); record in `CHANGELOG.md`,
`docs/GAPS.md` rows 47b and 47c, and `CLAUDE.md`, "Console safety". The cues were written again on
alpha.10 with write calls only, the console's Lua memory read between songs (8.8 to 13.8 MB).

## Setup (sent through the console's plugin)

Backup `Christmas 2026_mcp_1203_1633`, taken before the first write. Undo group `dec-6-13-setup`
(closed): one Oops reverts the 25 commands. The show was not saved by this job.

| Weekend | Song (Planning Center title) | Sequence | Executor |
| --- | --- | --- | --- |
| Dec 6 (plan 91338105) | The First Noel (Highlands Worship) | 20 | Page 6.106 |
| | Repeat The Sounding Joy | 21 | Page 6.107 |
| | Holy Forever (Christmas) | 22 | Page 6.108 |
| | O Come All Ye Faithful (His Name Shall Be) | 23 | Page 6.109 |
| | Angels We Have Heard On High-Kim Walker | 24 | Page 6.110 |
| Dec 13 (plan 91338106) | The Blessing | 25 | Page 7.106 |
| | Joy to the World (Unspeakable Joy) | 26 | Page 7.107 |
| | Manger to the Cross | 12 (his, from Nov 29) | Page 7.108 |
| | Christmas Carol Medley | 27 | Page 7.109 |

Per new song: `Copy Sequence 4 At Sequence <n>` (Sequence 4 `What A Beautiful Name` is an empty
one-cue placeholder: its export holds no values), `Label Sequence <n> "<title>"`,
`Assign Sequence <n> At Page <p>.<e>`. With `ma3_set` (not in the undo group): `HEIGHT` 2 and
`KEYPRESS` Off on the 1xx executors, `KEYPRESS` Select and `FADER` Master on their 2xx halves.

## Calls I made

- **Joy to the World (Carol) has no sequence of its own.** Planning Center: "1 Verse, freely as the
  previous song ends." It becomes the last cues of Sequence 21, so Dec 6 fits the five song executors.
- **Dec 13 uses his Sequence 12 for Manger to the Cross.** The plan says `Acoustic` (two leaders).
  His full-band cues are on the page so nothing of his is copied or changed; whether the acoustic
  version needs its own sequence is open until its recording is measured.
- No timecode shows for 20-27 (same as the Nov 22 songs).

## After his first look (2026-12-03)

Aaron: "the blessing is for child blessings, and we'll just use the existing message look for that".
The Blessing came off the Dec 13 page and the songs moved left: Page 7.106 Joy to the World
(Unspeakable Joy), 7.107 Manger to the Cross, 7.108 Christmas Carol Medley, 7.109 cleared (undo group
`dec13-page`, read back). Sequence 25 `The Blessing` was then deleted on his word ("yes, you can delete the blessing"; undo group
`dec13-blessing`, read back: the pool goes 24, 26, 27).

## Still to do

1. His run-through; his changes go into `docs/PROGRAMMING-STYLE.md`.
2. Manger (Acoustic): try the recording again; ask nothing, measure it, and offer an acoustic copy only
   if it differs from his full-band cues.
