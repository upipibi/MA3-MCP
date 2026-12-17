import json,math,sys,itertools
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import fx,obs,F
import fit,solve as S
sp=json.load(open(".cache/jobs/2026-12-10-key-calibration/spots.json"))
FT=0.3048
def points(h12,h34,ysign=1,xsign=1):
    return [(xsign*sp[c]["psn"][0],ysign*sp[c]["psn"][1],h) for c,h in zip("1234",(h12,h12,h34,h34))]
def solve_all(P,verbose=False):
    res={}
    for n in F:
        ob=[obs[c][n] for c in "1234"]
        starts=[np.array(list(fx[n]["pos"])+list(fx[n]["rot"]))]
        for dz in (0,90,180,270):
            starts.append(np.array([fx[n]["pos"][0],fx[n]["pos"][1],12,0,0,fx[n]["rot"][2]+dz]))
        best=None
        for s in starts:
            x,e=fit.lm(s,P,ob,it=300)
            if x[2]<0: continue
            if best is None or e<best[1]-1e-9: best=(x,e)
        res[n]=best
    return res
def score(res):
    v=[r[1] for r in res.values() if r is not None]
    return math.sqrt(np.mean(np.square(v))) if len(v)==len(res) else float("nan")
if __name__=="__main__":
    print("hypotheses (rms residual deg over 8 lights):")
    for name,P in [("heights 2ft/4ft above deck",points(2*FT,4*FT)),("marker height 1.6 m all",points(1.6,1.6)),("all on deck z=0",points(0,0)),
                   ("2/4 ft + 0.4",points(2*FT+.4,4*FT+.4)),("2/4 ft + 0.8",points(2*FT+.8,4*FT+.8)),("2/4ft, Y flipped",points(2*FT,4*FT,-1)),("2/4ft, X flipped",points(2*FT,4*FT,1,-1)),("4ft/2ft swapped",points(4*FT,2*FT))]:
        r=solve_all(P); print("  %-28s %.3f"%(name,score(r)), " worst %.2f"%max((v[1] if v else 99) for v in r.values()))
    P=points(2*FT,4*FT); r=solve_all(P)
    out={}
    print("\nfixture | new pos m (x y z) | new rot (x y z) | moved ft | rot change | residual deg | miss at spots, in")
    for n in F:
        x,e=r[n]; old=np.array(list(fx[n]["pos"])+list(fx[n]["rot"]))
        errs=fit.errs(x,P,[obs[c][n] for c in "1234"])
        miss=[math.radians(a)*np.linalg.norm(np.array(p)-x[:3])/0.0254 for a,p in zip(errs,P)]
        olderr=fit.errs(old,P,[obs[c][n] for c in "1234"])
        oldmiss=[math.radians(a)*np.linalg.norm(np.array(p)-old[:3])/FT for a,p in zip(olderr,P)]
        print(n,"|",np.round(x[:3],2),"|",np.round(x[3:6],1),"| %.1f"%(np.linalg.norm(x[:3]-old[:3])/FT),"|",np.round(x[3:6]-old[3:6],1),"| %.2f"%e,"|",[round(m,1) for m in miss],"| current patch misses ft:",[round(m,1) for m in oldmiss])
        out[n]={"pos":[float(v) for v in x[:3]],"rot":[float(v) for v in x[3:6]],"resid_deg":e,"old_pos":[float(v) for v in old[:3]],"old_rot":[float(v) for v in old[3:6]]}
    json.dump(out,open(".cache/jobs/2026-12-10-key-calibration/result.json","w"),indent=1)
