import json,subprocess,sys,time
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
import write as Wm
def call(tool,args):
    r=subprocess.run(["python3","tools/mcp_call.py",tool,json.dumps(args)],capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except Exception: sys.exit("call failed: "+(r.stdout+r.stderr)[:400])
def read(n):
    d=call("ma3_object",{"address":Wm.P+str(Wm.IDX[n])}); p=d["properties"]; time.sleep(0.3)
    return p["FID"],[p["POSX"],p["POSY"],p["POSZ"],p["ROTX"],p["ROTY"],p["ROTZ"]]
which=sys.argv[1]; fids=[int(a) for a in sys.argv[2:]]
for n in fids:
    fid,_=read(n)
    if fid!=n: sys.exit("path for %d holds FID %s: nothing sent"%(n,fid))
cmds=[c for n in fids for c in Wm.cmd(n,which)]
r=call("ma3_commands",{"commands":cmds,"undo_group":"key-calibration","stop_on_error":True,"close_undo":True})
bad=[x for x in r["results"] if x["result"]!="OK"]
print("sent",r["sent"],"of",r["total"],"not OK:",bad)
ok=True
for n in fids:
    fid,v=read(n); w=Wm.W[str(n)]
    want=(w["pos"][:2]+[w["pos"][2]-Wm.PARENT_Z]+w["rot"]) if which=="new" else (w["old_pos"]+w["old_rot"])
    d=max(abs(a-b) for a,b in zip(v,want)); ok&=d<0.006
    print(n,"read back",[round(x,3) for x in v],"max diff %.4f"%d)
print("ALL MATCH" if ok else "MISMATCH")
