# teaches the controller on the console's own arithmetic (gen/man_sim.c): one 8 x 19 matrix and 8 fixed numbers for every thirtieth of a second, written by a network that knows the target motion; PPO; random shoves.
# python3 train.py minutes out.npz .02 20 start.npz
import numpy as np,ctypes,jax,jax.numpy as jnp,time,sys,os,subprocess
subprocess.run('gcc -O3 -march=native -fopenmp -shared -fPIC -Wl,-Bsymbolic ../gen/man_sim.c -o man_sim.so -lm',shell=True,check=True); L=ctypes.CDLL('./man_sim.so'); L.init(); MZ=L.mansize(); P=lambda a:a.ctypes.data_as(ctypes.c_void_p); fl=ctypes.c_float; NF,NA=19,8
z=np.load('../gen/man_ref.npz'); R=z['R'].astype(np.float32).copy(); TN=len(R); run_,flip_=int(z['run'])//2,int(z['flip'])//2; zone=np.zeros(TN,np.float32); zone[4:run_-6]=1.; zone[flip_+52:]=.6
def feats():
    a=R[:,:12]; t=np.arange(TN)/TN; return np.concatenate([np.sin(a),np.cos(a),R[:,12:24]/8,R[:,24:25]/40-1,R[:,25:27]/100,np.stack([np.sin(2*np.pi*t*k) for k in(.5,1,2,4)]+[np.cos(2*np.pi*t*k) for k in(.5,1,2,4)],1)],1).astype(np.float32)
E=jnp.array(feats())
def mlp(n,x):
    for l in n[:-1]: x=jnp.tanh(x@l['w']+l['b'])
    return x@n[-1]['w']+n[-1]['b']
def gains(p): o=mlp(p['p'],E).reshape(TN,NA,NF+1)*.5; return o[...,:NF],o[...,NF]+p['dk']
value=lambda p,t,f:mlp(p['v'],jnp.concatenate([E[t],f],-1))[...,0]
SD=.08; KU=10430.378/32/4
def loss(p,t,f,a,lp0,adv,ret,wj):
    K,k=gains(p); m=jnp.einsum('nij,nj->ni',K[t],f)+k[t]; lp=-.5*jnp.sum(((a-m)/SD)**2,-1); r=jnp.exp(jnp.clip(lp-lp0,-5,5)); pg=-jnp.minimum(r*adv,jnp.clip(r,.8,1.2)*adv).mean(); v=((value(p,t,f)-ret)**2).mean(); return pg+.5*v+wj*(K**2).sum((1,2)).mean()+1e-3*(m**2).sum(-1).mean()+.05*(jnp.clip(jnp.abs(K)-1.45,0)**2).sum(),(pg,v)
@jax.jit
def upd(p,mo,ve,n,lr,wj,*b):
    g,_=jax.grad(loss,has_aux=True)(p,*b,wj); nm=jnp.sqrt(sum(jnp.sum(x**2) for x in jax.tree.leaves(g))); g=jax.tree.map(lambda x:x*jnp.minimum(1,1./(nm+1e-9)),g); mo=jax.tree.map(lambda a,b:.9*a+.1*b,mo,g); ve=jax.tree.map(lambda a,b:.999*a+.001*b*b,ve,g); return jax.tree.map(lambda a,m_,v_:a-lr*(m_/(1-.9**n))/(jnp.sqrt(v_/(1-.999**n))+1e-6),p,mo,ve),mo,ve
gj=jax.jit(gains); vj=jax.jit(value); Kq=lambda K:np.clip(np.round(np.array(K)*KU),-127,127)/KU
def evaluate(K,k,trials=256,hit=0.,hm=0.,seed=5,start=0):
    L.seed(seed); S=np.zeros((trials,MZ//2),np.int16); T=np.full(trials,start,np.int32); F=np.zeros((trials,NF),np.float32); rw=np.zeros(trials,np.float32); d=rw.copy()
    for n in range(trials): L.place(P(R[start].copy()),ctypes.c_void_p(S[n].ctypes.data))
    S[:,26:52]+=np.round(np.random.default_rng(seed).normal(size=(trials,26))*5).astype(np.int16); al=np.ones(trials,bool); end=np.full(trials,TN)
    for t in range(start,TN-1):
        a=(np.einsum('ij,nj->ni',K[t],F)+k[t]).astype(np.float32); L.envstep(trials,P(S),P(T),P(a),P(R),TN,fl(hit),fl(hm),P(zone),P(F),P(rw),P(d),0,fl(0)); b=al&(d==1); end[b]=t; al&=~b
    return al.mean(),end
if __name__=="__main__":
    N,TT=1024,24; mins=float(sys.argv[1]); out=sys.argv[2]; hitp,hitm=float(sys.argv[3]),float(sys.argv[4]); rg=np.random.default_rng(0); q=np.load(sys.argv[5],allow_pickle=True)['p'].item(); p=jax.tree.map(np.array,q)
    p.setdefault('dk',np.zeros((TN,NA),np.float32))
    p=jax.tree.map(lambda x:jnp.array(x,jnp.float32),p); mo=jax.tree.map(jnp.zeros_like,p); ve=mo; S=np.zeros((N,MZ//2),np.int16); T=np.zeros(N,np.int32); F=np.zeros((N,NF),np.float32); L.seed(1); L.resetall(N,P(S),P(T),P(R),TN,P(F)); n=0; t0=time.time(); it=0; best=-1
    while (el:=time.time()-t0)<mins*60:
        K,k=map(np.array,gj(p)); X=[[] for _ in range(6)]; cur=min(1,.4+el/(mins*60)*2)
        for s in range(TT):
            m=np.einsum('nij,nj->ni',K[T],F)+k[T]; a=(m+rg.normal(size=m.shape)*SD).astype(np.float32); t_,f_=T.copy(),F.copy(); rw=np.zeros(N,np.float32); d=rw.copy(); L.envstep(N,P(S),P(T),P(a),P(R),TN,fl(hitp*cur),fl(hitm*cur),P(zone),P(F),P(rw),P(d),1,fl(flip_-3))
            for q_,v in zip(X,(t_,f_,a,-.5*(((a-m)/SD)**2).sum(1),rw,d)): q_.append(v)
        t_,f_,a,lp,rw,d=map(np.array,X); V=np.array(vj(p,np.concatenate([t_,T[None]]),np.concatenate([f_,F[None]]))); adv=np.zeros_like(rw); g=0; G,LM=.96,.95
        for s in range(TT-1,-1,-1): nx=np.where(d[s]==1,0,np.where(d[s]==2,V[s],V[s+1])); dl=rw[s]+G*nx-V[s]; g=dl+G*LM*(d[s]==0)*g; adv[s]=g
        ret=adv+V[:-1]; b=[t_.ravel(),f_.reshape(-1,NF),a.reshape(-1,NA),lp.ravel(),((adv-adv.mean())/(adv.std()+1e-6)).ravel(),ret.ravel()]; M=len(b[0]); lr=3e-4*(1-.8*el/(mins*60))
        for e in range(4):
            ix=rg.permutation(M)
            for q_ in range(0,M,M//4): j=ix[q_:q_+M//4]; n+=1; p,mo,ve=upd(p,mo,ve,n,lr,3e-4,*[c[j] for c in b])
        it+=1
        if it%40==1:
            K,k=gj(p); K=Kq(K); k=np.array(k); e0=evaluate(K,k,128)[0]; e1=evaluate(K,k,256,.02,20.)[0]; sc_=e0+e1; print(f"{el/60:.1f} min it {it} reward {rw.mean():.3f} falls/s {30*(d==1).mean():.2f} whole scene {e0:.2f} with hits {e1:.2f} |K| {np.abs(K).mean():.2f} max {np.abs(K).max():.2f}",flush=True)
            if sc_>=best: best=sc_; np.savez(out,p=np.array(jax.tree.map(np.array,p),dtype=object),K=K,k=k)
