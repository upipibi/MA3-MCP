import sys,math,json
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import fx,obs,F
import fit,final,cv,solve as S
sp=json.load(open(".cache/jobs/2026-12-10-key-calibration/spots.json"))
CAM=np.array(json.load(open(".cache/jobs/2026-12-10-key-calibration/job.json"))["camera"])   # the tracking camera, from OpenFollow's settings; FT=0.3048
def pts(mode,h12=2*FT,h34=4*FT):
    out=[]
    for c,h in zip("1234",(h12,h12,h34,h34)):
        m=np.array(sp[c]["psn"][:2])
        if mode=="asis": f=1.0
        elif mode=="base": f=(CAM[2]-h)/CAM[2]            # floor circle laid on the image of the target
        elif mode=="star": f=(CAM[2]-h)/(CAM[2]-1.6)      # the 1.6 m star laid on the image of the target
        xy=CAM[:2]+(m-CAM[:2])*f; out.append((xy[0],xy[1],h))
    return out
def report(name,P):
    z=[];loo=[];pos=[]
    for n in F:
        ob=[obs[c][n] for c in "1234"]
        x=cv.lmp(cv.start(n),P,ob,0); z+=fit.errs(x,P,ob); pos.append(x[:3])
        for k in range(4):
            idx=[i for i in range(4) if i!=k]
            xx=cv.lmp(cv.start(n),[P[i] for i in idx],[ob[i] for i in idx],2.0)
            loo.append(S.angerr(xx[:3],tuple(xx[3:6]),P[k],*ob[k]))
    pos=np.array(pos)
    print("%-34s level-fit rms %.2f deg | leave-one-out %.2f | heights %.1f..%.1f (sd %.2f) | y %.1f..%.1f"%(name,math.sqrt(np.mean(np.square(z))),math.sqrt(np.mean(np.square(loo))),pos[:,2].min(),pos[:,2].max(),pos[:,2].std(),pos[:,1].min(),pos[:,1].max()))
if __name__=="__main__":
    for mode in ("asis","base","star"):
        report(mode+" 2ft/4ft",pts(mode))
    report("base, all on deck h=0",pts("asis",0,0))
    for h12,h34 in ((0.61,1.22),(1.0,1.6),(1.2,2.4),(0.3,0.6),(0,1.22),(0.61,2.0)):
        report("base h=%.2f/%.2f"%(h12,h34),pts("base",h12,h34))
