import json, sys
P = "Root 14.10.7.1.2"; A = P + ".8.3"; B = A + ".1"; MODE = "Root 14.10.6.5.6.2"
def grouping(addr, name, fid):
    return ['Store %s /NC' % addr, 'Assign FixtureType "### Grouping" At %s' % addr, 'Set %s Property "Name" "%s" "FID" %d' % (addr, name, fid)]
def string(i, name, gfid, uni, fid0):
    s = "%s.%d" % (B, i); r = "%s.1 Thru %s.100" % (s, s)
    c = grouping(s, name, gfid) + ['Store %s.%d /NC' % (s, k) for k in range(1, 101)]
    c += ['Assign %s At %s' % (MODE, r), 'Set %s Property "Name" "LED - RGB"' % r, 'Set %s Property "Patch" "%d.1"' % (r, uni), 'Set %s Property "FID" %d' % (r, fid0)]
    return c
strings = [(1, "Grp 35", 30035, 80, 100010), (2, "Grp 36", 30036, 81, 100110), (3, "Grp 37", 30037, 82, 100210), (4, "Grp 38", 30038, 83, 100310),
           (5, "Grp 39", 30039, 84, 100410), (6, "Grp 40", 30040, 85, 100510)]
which = sys.argv[1]
if which == "1": cmds = grouping(A, "Platforms", 30000) + grouping(B, "Left Platform", 30001) + string(*strings[0])
else: cmds = string(*strings[int(which) - 1])
print(json.dumps({"commands": cmds, "stop_on_error": True}))
