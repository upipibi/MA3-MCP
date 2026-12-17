#!/usr/bin/env python3
"""Plan for a group of the middle yoke (head 3 of 5) of every Tornado bar, taken from his
`Yoke Sections` group in his own left-to-right order, on one grid line.
usage: plan.py <groups.json> <source group no> <new group no> <plan.json>"""
import json, re, sys
gr = json.load(open(sys.argv[1])); src_no = int(sys.argv[2]); new_no = int(sys.argv[3])
NAME = "Yoke Sections Middle"
src = next(g for g in gr["rows"] if g["no"] == src_no)
assert src["name"] == "Yoke Sections" and src["member_count"] == 120, src["name"]
assert all(g["no"] != new_no for g in gr["rows"]), f"Group {new_no} must be empty"
order = sorted(src["member_details"], key=lambda m: m["x"])
assert [m["x"] for m in order] == list(range(120)) and {m["y"] for m in order} == {0}
members = []
for m in order:
    bar, head = re.fullmatch(r"Fixture (11\d\d)\.2\.(\d)", m["address"]).groups()
    if head == "3":
        members.append({"id": f"{bar}.2.3", "sf_index": m["sf_index"], "x": len(members), "y": 0, "from_x": m["x"]})
assert len(members) == 24 and len({k["id"] for k in members}) == 24
assert sorted(int(k["id"][:4]) for k in members) == list(range(1101, 1125))
cmds = ["ClearSelection"]
for k in members: cmds += [f"Grid {k['x']}/{k['y']}", f"Fixture {k['id']}"]
cmds += [f'Store Group {new_no} "{NAME}"', "ClearSelection"]
json.dump({"group": new_no, "name": NAME, "source": src_no, "members": members, "commands": cmds},
          open(sys.argv[4], "w"), indent=1)
print(new_no, NAME, len(members), "members,", len(cmds), "commands")
print(" order:", " ".join(k["id"][:4] for k in members))
print(" source x:", [k["from_x"] for k in members])
print(" first:", cmds[:5], "last:", cmds[-2:])
