import json,math,sys
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import fx,obs,F,R,fixR,beam,run
ORDER,SG,PS,TS,TAX="zxy",1,1,1,"x"
M2F=3.28084
def predict(pos,rot,P):
    """pan,tilt (deg) that makes a fixture at pos/rot hit point P"""
    d=fixR(rot,ORDER,SG).T@(np.asarray(P)-pos); d/=np.linalg.norm(d)
    # beam = Rz(pan) Rx(tilt) (0,0,-1) = (sin p sin t... ) solve numerically by closed form
    # Rx(t)(0,0,-1) = (0, sin t, -cos t); Rz(p) -> (-sin p sin t, cos p sin t, -cos t)
    t=math.acos(max(-1,min(1,-d[2])))
    p=math.atan2(-d[0],d[1])
    return math.degrees(p),math.degrees(t)
def angerr(pos,rot,P,pan,tilt):
    a=fixR(rot,ORDER,SG)@beam(pan,tilt,PS,TS,TAX)
    b=np.asarray(P)-pos; b=b/np.linalg.norm(b)
    return math.degrees(math.acos(max(-1,min(1,a@b))))
if __name__=="__main__":
    o=run(ORDER,SG,PS,TS,TAX)
    print("where the current patch says the beams cross (m | ft):")
    for c in "1234":
        x=o[c][0]; print(" spot",c,np.round(x,2),"|",np.round(x*M2F,1))
    print("\nmiss of each light from that crossing point, ft (cue 1..4), and angle error deg:")
    for i,n in enumerate(F):
        print(" ",n," ".join("%5.1f"%(o[c][1][i]*M2F) for c in "1234"),"  | "," ".join("%4.1f"%angerr(fx[n]["pos"],fx[n]["rot"],o[c][0],*obs[c][n]) for c in "1234"),"| dist m",round(float(np.linalg.norm(fx[n]["pos"]-o["1"][0])),1))
    # leave-one-out: which light disagrees most with the other seven
    print("\nleave-one-out: rms miss (ft) of the other seven when one light is dropped")
    for n in F:
        use=[m for m in F if m!=n]; oo=run(ORDER,SG,PS,TS,TAX,use)
        print(" drop",n,"%.2f"%(M2F*math.sqrt(np.mean([r*r for c in oo for r in oo[c][1]]))))
