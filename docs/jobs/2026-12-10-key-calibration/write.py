import json,sys,subprocess
W=json.load(open(".cache/jobs/2026-12-10-key-calibration/write.json"))
P="Root 14.10.7.1.2.9."; IDX={1818:3,1812:4,1811:5,1813:6,1814:7,1815:8,1816:9,1817:10}
PARENT_Z=0.4   # Key / Wash grouping sits 0.4 m up; child positions are relative to it (MA help, qsg_3d_setup)
def cmd(n,which="new"):
    w=W[str(n)]; pos=w["pos"] if which=="new" else w["old_pos"]; rot=w["rot"] if which=="new" else w["old_rot"]
    z=pos[2]-PARENT_Z if which=="new" else pos[2]
    vals=[("PosX","%.3f"%pos[0]),("PosY","%.3f"%pos[1]),("PosZ","%.3f"%z),("RotX","%.2f"%rot[0]),("RotY","%.2f"%rot[1]),("RotZ","%.2f"%rot[2])]
    return ['Set %s%d Property "%s" "%s"'%(P,IDX[n],k,v) for k,v in vals]
if __name__=="__main__":
    which=sys.argv[1]; fids=[int(a) for a in sys.argv[2:]]
    cmds=[c for n in fids for c in cmd(n,which)]
    for c in cmds: print(c)
