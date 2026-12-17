import json,subprocess,sys,time
P="Root 14.10.7.1.2.9.1."   # edit copy: Key / Wash > Fuze Profile grouping > MArker n
OLD={1:[0.0,-3.6,0.3],2:[-1.6,-3.7,-0.1]}
NEW={1:[0.0,0.0,-0.8],2:[0.0,0.0,-0.8]}   # the two groupings above them are 0.4 m up each
def call(tool,args):
    r=subprocess.run(["python3","tools/mcp_call.py",tool,json.dumps(args)],capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except Exception: sys.exit("call failed: "+(r.stdout+r.stderr)[:400])
def read(i):
    p=call("ma3_object",{"address":P+str(i)})["properties"]; time.sleep(0.3)
    return p.get("NAME"),p.get("CID"),[p["POSX"],p["POSY"],p["POSZ"]]
which=NEW if sys.argv[1]=="new" else OLD
for i in (1,2):
    name,cid,pos=read(i)
    if name!="MArker %d"%i or cid!=i: sys.exit("path %d holds %s CID %s: nothing sent"%(i,name,cid))
    print("before",name,[round(v,3) for v in pos])
cmds=['Set %s%d Property "%s" "%.3f"'%(P,i,k,v) for i in (1,2) for k,v in zip(("PosX","PosY","PosZ"),which[i])]
r=call("ma3_commands",{"commands":cmds,"undo_group":"key-calibration-markers","stop_on_error":True,"close_undo":True})
print("sent",r["sent"],"of",r["total"],"not OK:",[x for x in r["results"] if x["result"]!="OK"])
ok=True
for i in (1,2):
    name,cid,pos=read(i); d=max(abs(a-b) for a,b in zip(pos,which[i])); ok&=d<0.002
    print("after ",name,[round(v,3) for v in pos])
print("ALL MATCH" if ok else "MISMATCH")
