import math,sys,itertools
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import R,fixR,beam
import solve as S
def resid(x,pts,pt,order="zxy"):
    pos=x[:3];Rm=fixR(tuple(x[3:6]),order,1);r=[]
    for P,(pan,tilt) in zip(pts,pt):
        a=Rm@beam(pan,tilt,1,1,"x"); b=np.asarray(P)-pos; b=b/np.linalg.norm(b)
        r+=list(np.degrees(np.cross(a,b)))   # 3 comps, rank 2; small-angle error in deg
        if a@b<0: r+=[180.0]
        else: r+=[0.0]
    return np.array(r)
def lm(x0,pts,pt,order="zxy",it=200):
    x=np.array(x0,float);lam=1e-2;r=resid(x,pts,pt,order);c=r@r
    for _ in range(it):
        J=np.zeros((len(r),6))
        for k in range(6):
            h=1e-5;xx=x.copy();xx[k]+=h;J[:,k]=(resid(xx,pts,pt,order)-r)/h
        A=J.T@J;g=J.T@r
        while True:
            try: dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-12),-g)
            except np.linalg.LinAlgError: lam*=10;continue
            r2=resid(x+dx,pts,pt,order);c2=r2@r2
            if c2<c: x=x+dx;r=r2;lam=max(lam/3,1e-9);done=abs(c-c2)<1e-14;c=c2;break
            lam*=4
            if lam>1e12: done=True;break
        if done:break
    x[3:6]=[(v+180)%360-180 for v in x[3:6]]
    return x,math.sqrt(c/len(pts))
def errs(x,pts,pt,order="zxy"):
    return [S.angerr(x[:3],tuple(x[3:6]),P,*a) for P,a in zip(pts,pt)]
if __name__=="__main__":
    # 1. synthetic: known pose -> pan/tilt -> recover from a bad start
    true=np.array([6.7,-16.7,11.8,2.0,-3.0,101.0]);pts=[(-10,-3,.6),(9,-3,.6),(11,2,1.2),(-12,1,1.2)]
    pt=[S.predict(true[:3],tuple(true[3:6]),P) for P in pts]
    x,e=lm([3,-12,9,0,0,80],pts,pt);print("synthetic recovered:",np.round(x,3),"rms deg %.5f"%e)
    # 2. MA's worked example
    pts=[(2,2,0),(2,-2,0),(-2,-2,0),(-2,2,0)];pt=[(28,43),(44,38),(38,32),(31,33)]
    print("MA expects pos 4.146 1.5875 6.2859 rot -3.222 4.18 4.105")
    best=[]
    for order in ("zxy","zyx","xyz","yxz","xzy","yzx"):
        for s in itertools.product((-5,5),(-5,5),(3,8),(0,),(0,),(0,90,180,270)):
            x,e=lm(s,pts,pt,order,it=80);best.append((e,order,tuple(np.round(x,3))))
    best.sort(key=lambda b:b[0])
    seen=set()
    for b in best:
        k=(b[1],tuple(np.round(b[2],1)))
        if k in seen: continue
        seen.add(k);print(" rms %.3f deg"%b[0],b[1],b[2])
        if len(seen)>8:break
    print(" residual at MA's own answer:",[round(v,2) for v in errs(np.array([4.146,1.5875,6.2859,-3.222,4.18,4.105]),pts,pt)])
