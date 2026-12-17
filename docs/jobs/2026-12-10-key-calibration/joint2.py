import sys,math,json
import numpy as np
sys.path.insert(0,".cache/jobs/2026-12-10-key-calibration")
from conv import fx,obs,F
import fit,cv,solve as S,parallax as PX
IN=0.0254; H12=23.375*IN; H34=46.75*IN
P0=np.array(PX.pts("base",H12,H34))      # circle was laid on each mark: mark is on the camera ray at its measured height
SA=0.4
def unpack(v):
    L={n:v[i*6:i*6+6] for i,n in enumerate(F)}; sp=v[48:56].reshape(4,2); return L,sp
def resid(v,srot,s12,s34):
    L,sp=unpack(v); r=[]
    P=[(sp[k][0],sp[k][1],P0[k][2]) for k in range(4)]
    for n in F:
        r.append(fit.resid(L[n],P,[obs[c][n] for c in "1234"]))
        r.append(np.array([L[n][3]*SA/srot,L[n][4]*SA/srot]))
    for k in range(4):
        s=s12 if k<2 else s34
        r.append((sp[k]-P0[k][:2])*SA/s)
    return np.concatenate(r)
def solve(srot,s12,s34,it=60):
    v=np.concatenate([cv.lmp(cv.start(n),[tuple(p) for p in P0],[obs[c][n] for c in "1234"],srot) for n in F]+[P0[:,:2].ravel()])
    f=lambda u: resid(u,srot,s12,s34)
    r=f(v);c=r@r;lam=1e-2
    for _ in range(it):
        J=np.zeros((len(r),len(v)))
        for k in range(len(v)):
            u=v.copy();u[k]+=1e-5;J[:,k]=(f(u)-r)/1e-5
        A=J.T@J;g=J.T@r;d=False
        while True:
            dx=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-12),-g);r2=f(v+dx);c2=r2@r2
            if c2<c: d=abs(c-c2)<1e-10;v=v+dx;r=r2;c=c2;lam=max(lam/3,1e-9);break
            lam*=4
            if lam>1e12:d=True;break
        if d:break
    return v
def summary(v):
    L,sp=unpack(v); P=[(sp[k][0],sp[k][1],P0[k][2]) for k in range(4)]
    e=[a for n in F for a in fit.errs(L[n],P,[obs[c][n] for c in "1234"])]
    return L,sp,P,math.sqrt(np.mean(np.square(e))),max(e)
if __name__=="__main__":
    print("ray-corrected spots (m):",np.round(P0,2).tolist())
    for srot,s12,s34 in ((2,0.3,1.0),(1,0.3,1.0),(3,0.3,1.0),(2,0.15,0.5),(2,0.3,2.0),(2,1.0,1.0)):
        v=solve(srot,s12,s34); L,sp,P,rms,worst=summary(v)
        sh=(sp-P0[:,:2])
        print("prior rot %.0f deg, spots %.2f/%.2f m: aim rms %.2f worst %.2f | spot shifts (m)"%(srot,s12,s34,rms,worst),np.round(sh,2).tolist(),"| light z %.1f..%.1f"%(min(L[n][2] for n in F),max(L[n][2] for n in F)),"| max tilt %.1f"%max(max(abs(L[n][3]),abs(L[n][4])) for n in F))
