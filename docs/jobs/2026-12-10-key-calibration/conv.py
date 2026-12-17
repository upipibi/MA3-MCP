import json,re,itertools,math,sys
import numpy as np
D=".cache/jobs/2026-12-10-key-calibration/"
pt=json.load(open(D+"pt.json"))
def val(s): return float(re.search(r'AbsolutePhys="\*?(-?[\d.]+)"',s[0]).group(1))
F=list(range(1811,1819))
fx={}
for n in F:
    p=json.load(open(D+"fx%d.json"%n))["properties"]
    fx[n]=dict(pos=np.array([p["POSX"],p["POSY"],p["POSZ"]]),rot=(p["ROTX"],p["ROTY"],p["ROTZ"]))
obs={c:{n:(val(pt[c][str(n)]["Pan"]),val(pt[c][str(n)]["Tilt"])) for n in F} for c in "1234"}
def R(axis,deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a)
    return {"x":np.array([[1,0,0],[0,c,-s],[0,s,c]]),"y":np.array([[c,0,s],[0,1,0],[-s,0,c]]),"z":np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def fixR(rot,order,sg):
    M=np.eye(3)
    for ax in order: M=M@R(ax,sg*rot["xyz".index(ax)])
    return M
def beam(pan,tilt,ps,ts,tax):
    return R("z",ps*pan)@R(tax,ts*tilt)@np.array([0,0,-1.0])
def nearest(lines):
    A=np.zeros((3,3));b=np.zeros(3)
    for o,d in lines:
        P=np.eye(3)-np.outer(d,d);A+=P;b+=P@o
    x=np.linalg.solve(A,b)
    res=[np.linalg.norm((np.eye(3)-np.outer(d,d))@(x-o)) for o,d in lines]
    return x,res
def run(order,sg,ps,ts,tax,use=F):
    out={}
    for c in "1234":
        lines=[(fx[n]["pos"],fixR(fx[n]["rot"],order,sg)@beam(*obs[c][n],ps,ts,tax)) for n in use]
        out[c]=nearest(lines)
    return out
if __name__=="__main__":
    rows=[]
    for order in itertools.permutations("xyz"):
        for sg in(1,-1):
            for ps in(1,-1):
                for ts in(1,-1):
                    for tax in "xy":
                        o=run(order,sg,ps,ts,tax)
                        rms=math.sqrt(np.mean([r*r for c in o for r in o[c][1]]))
                        rows.append((rms,"".join(order),sg,ps,ts,tax,o))
    rows.sort(key=lambda r:r[0])
    for r in rows[:12]:
        print("rms %.2f m"%r[0],r[1:6],[tuple(round(float(v),1) for v in r[6][c][0]) for c in "1234"])
    print("worst rms %.1f"%rows[-1][0], "count",len(rows))
