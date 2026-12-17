# Group 510: the middle yoke of every Tornado bar (2026-12-01)

Aaron: "can you create a group that is the middle light of each tornado?"

A Tornado bar has five yokes (`Fixture <bar>.2.1` .. `.2.5`), each with eight ring LEDs and a beam
below it. The middle light is yoke 3. Selecting the yoke reaches its ring and beam too, which is how
his `Yoke Sections` group works.

**Found on the way: the group pool was renumbered since 2026-11-19.** The Tornado family moved from
the 600s to the 500s (500 `Tornado`, 502 `Rings`, 503 `Ring Sections`, 505 `Yokes`, 506 `Yoke
Sections`, 507 unnamed, the beams). The two groups this project made on 2026-11-19 stayed behind at
608 `Yoke Sections Odd` and 609 `Yoke Sections Even`. `docs/CONVENTIONS.md`, "Groups", has the pool
as read today.

Source: Group 506 `Yoke Sections`, 120 yokes on one grid line, bars 1101 to 1124 in number order
(he re-ordered it since November), heads 5 to 1 inside a bar.

Built (`plan.py`, `plan.json`): **Group 510 `Yoke Sections Middle`** = `Fixture 1101.2.3` ..
`Fixture 1124.2.3`, 24 yokes on one grid line x 0..23 in the order of 506. Number 510, not 508: I had
left 508 and 509 free for Odd and Even. He keeps those at 608 and 609 ("I have them where I want
them"), so nothing moves.

Run, on the console (onPC was not running): backup `Christmas 2026_mcp_1201_2121`; 52 commands in
undo group `tornado-middle`, closed (`Reset Selection 1 MAtricks`, `ClearSelection`, `Grid x/0` +
`Fixture <bar>.2.3` per bar, `Store Group 510 "Yoke Sections Middle"`, `ClearSelection`). All OK in
79 ms. Verified from a fresh read: 24 members, every grid position as planned; groups 500 to 507
unchanged. The job cleared Aaron's selection and reset his selection MAtricks; it did not save the
show beyond the backup's own save.

Note for readers of `ma3_groups`: `member_details` come back in fixture-index order, not selection
order. The grid `x` is the order.
