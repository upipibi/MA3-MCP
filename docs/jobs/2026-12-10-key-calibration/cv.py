import sys,math,json
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import fx,obs,F
import fit,final,solve as S
P=final.points(2*0.3048,4*0.3048)
def lmp(x0,pts,pt,sig_rot,sig_aim=0.4,it=300):
    """6-dof fit with a prior rx,ry ~ N(0,sig_rot). sig_rot=None -> free, 0 -> locked to 0"""
    free=[0,1,2,5] if sig_rot==0 else [0,1,2,3,4,5]
    x=np.array(x0,float)
    if sig_rot==0: x[3]=x[4]=0
    def f(v):
        r=fit.resid(v,pts,pt)
        if sig_rot: r=np.concatenate([r,[v[3]*sig_aim/sig_rot,v[4]*sig_aim/sig_rot]])
        return r
    r=f(x);c=r@r;lam=1e-2
    for _ in range(it):
        J=np.zeros((len(r),len(free)))
        for j,k in enumerate(free):
            xx=x.copy();xx[k]+=1e-5;J[:,j]=(f(xx)-r)/1e-5
        A=J.T@J;g=J.T@r;d=False
        while True:
            dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-12),-g);xn=x.copy();xn[free]+=dx;r2=f(xn);c2=r2@r2
            if c2<c: d=abs(c-c2)<1e-14;x=xn;r=r2;c=c2;lam=max(lam/3,1e-9);break
            lam*=4
            if lam>1e12:d=True;break
        if d:break
    return x
def start(n):
    r=json.load(open(".cache/jobs/2026-12-10-key-calibration/result.json"))[str(n)]
    return np.array(r["pos"]+[0,0,r["rot"][2]])
if __name__=="__main__":
    models=[("z only",0),("prior 1 deg",1.0),("prior 2 deg",2.0),("prior 4 deg",4.0),("free",None)]
    print("leave-one-spot-out: error (deg) predicting the left-out spot, rms over 8 lights x 4 spots")
    for name,sg in models:
        errs=[];per={}
        for n in F:
            ob=[obs[c][n] for c in "1234"]
            for k in range(4):
                idx=[i for i in range(4) if i!=k]
                x=lmp(start(n),[P[i] for i in idx],[ob[i] for i in idx],sg)
                e=S.angerr(x[:3],tuple(x[3:6]),P[k],*ob[k]);errs.append(e);per.setdefault(n,[]).append(e)
        print("  %-12s rms %.2f  worst %.2f  per light rms:"%(name,math.sqrt(np.mean(np.square(errs))),max(errs))," ".join("%d:%.1f"%(n,math.sqrt(np.mean(np.square(v)))) for n,v in per.items()))
