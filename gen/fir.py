# Tune the echo FIR so wave packets follow the deep-water law: group speed = c / (2 sqrt k).
# 8 signed 8-bit taps, nothing ever amplified. A constant phase offset p is left free: it shifts where
# crests sit inside a packet, not how fast packets of each wavelength travel.
import numpy as np
from scipy.optimize import linprog
m=np.arange(8); K=np.linspace(0,np.pi,200); AK=np.exp(-1j*np.outer(K,m)); th=np.arange(24)*2*np.pi/24; CAP=.9975
def fit(c,p,k0,k1,g):
    k=np.linspace(k0,k1,50); A=np.exp(-1j*np.outer(k,m)); T=g(k)*np.exp(-1j*(c*np.sqrt(k)-p)); G=[];h=[]
    for t in th:
        r=np.exp(-1j*t); G.append(np.hstack([(A*r).real,-np.ones((len(k),1))])); h.append((T*r).real)
        G.append(np.hstack([(AK*r).real,np.zeros((len(K),1))])); h.append(np.full(len(K),CAP-.006))
    s=linprog(np.r_[np.zeros(8),1],np.vstack(G),np.hstack(h),bounds=[(-.98,.98)]*8+[(0,None)]); return s.x[:8],s.x[8]
def report(q,c,k0,k1):
    k=np.linspace(k0,k1,121); H=np.exp(-1j*np.outer(k,m))@(np.array(q)/128); v=np.gradient(np.unwrap(-np.angle(H)),k); T=c/(2*np.sqrt(k)); G=np.abs(H)
    print("taps",list(map(int,q)),"max gain anywhere %.4f"%np.abs(AK@(np.array(q)/128)).max()); print(" wavelength  packet speed  theory  gain/pass"); 
    for i in range(6,116,18): print("  %5.1f       %.2f        %.2f    %.3f"%(2*np.pi/k[i],v[i],T[i],G[i]))
    s=slice(6,-6); print(" mean speed error %.1f%%, worst %.1f%%"%(100*np.mean(np.abs(v[s]/T[s]-1)),100*np.max(np.abs(v[s]/T[s]-1))))
if __name__=="__main__":
    c,k0,k1=2.5,.25,.95; g=lambda k:.992-.03*np.clip(k-.4,0,None); rng=np.random.default_rng(1); best=None
    k=np.linspace(k0,k1,80); A=np.exp(-1j*np.outer(k,m))
    for p in np.arange(.5,.95,.05):
        x,e=fit(c,p,k0,k1,g); T=g(k)*np.exp(-1j*(c*np.sqrt(k)-p)); J=lambda q:np.abs(A@(q/128)-T).max()+60*max(0,np.abs(AK@(q/128)).max()-CAP)
        q=np.round(x*128); b=J(q)
        for _ in range(9000):
            r=q.copy(); 
            for i in rng.integers(0,8,rng.integers(1,5)): r[i]+=rng.integers(-2,3)
            if np.abs(r).max()<=127 and (j:=J(r))<b: q,b=r,j
        if best is None or b<best[0]: best=(b,p,q)
    print("fit error %.3f offset %.2f"%best[:2]); report(best[2],c,k0,k1); open("taps.txt","w").write(" ".join(str(int(v)) for v in best[2]))
