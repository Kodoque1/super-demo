# search for a better push into the flip: only the open-loop part k of a window of steps, by evolution strategies, then hand back to training
import sys
from train import *
src,dst,a0,a1,start,stop=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); gens=int(sys.argv[7]); q=np.load(src,allow_pickle=True); K=q['K'].astype(np.float32); k=q['k'].astype(np.float32).copy(); rg=np.random.default_rng(1); n=256; D=(a1-a0)*NA; th=np.zeros(D,np.float32); mo=np.zeros(D); ve=np.zeros(D); sig=.07
def roll(kk,seed):       # kk: M x TN x NA
    M=len(kk); S=np.zeros((M,MZ//2),np.int16); T=np.full(M,start,np.int32); F=np.zeros((M,NF),np.float32); rw=np.zeros(M,np.float32); d=rw.copy(); L.seed(seed)
    for m in range(M): L.place(P(R[start].copy()),ctypes.c_void_p(S[m].ctypes.data))
    S[:,26:52]+=np.round(np.random.default_rng(seed).normal(size=(M//2,26))*4).astype(np.int16).repeat(2,0) if M>1 else 0; al=np.ones(M,bool); G=np.zeros(M); end=np.full(M,stop)
    for t in range(start,stop):
        a=(np.einsum('ij,nj->ni',K[t],F)+kk[:,t]).astype(np.float32); L.envstep(M,P(S),P(T),P(a),P(R),TN,fl(0),fl(0),P(zone),P(F),P(rw),P(d),0,fl(0)); b=al&(d==1); end[b]=t; al&=~b; G+=al*(.3+rw)
    return G,end
sm=np.array([1,2,3,2,1.]);sm/=sm.sum()
for g in range(gens):
    e=rg.normal(size=(n,a1-a0,NA)).astype(np.float32); e=np.apply_along_axis(lambda x:np.convolve(x,sm,'same'),1,e)*2 if g%1==0 else e; E2=np.stack([e,-e],1).reshape(2*n,-1); kk=np.repeat(k[None],2*n,0); kk[:,a0:a1]+=(th+sig*E2).reshape(2*n,a1-a0,NA); G,end=roll(kk,g); r=np.argsort(np.argsort(G))/(2*n-1)-.5; gr=(r[:,None]*E2).mean(0)/sig-.002*th; mo=.9*mo+.1*gr; ve=.99*ve+.01*gr*gr; th+=(.02*mo/(1-.9**(g+1))/(np.sqrt(ve/(1-.99**(g+1)))+1e-8)).astype(np.float32)
    if g%25==0: kk=np.repeat(k[None],64,0); kk[:,a0:a1]+=th.reshape(a1-a0,NA); G0,e0=roll(kk,999); print(g,'mean %.2f best %.2f centre %.2f falls at'%(G.mean(),G.max(),G0.mean()),np.percentile(e0,[10,50,90]).astype(int),flush=True)
k[a0:a1]+=th.reshape(a1-a0,NA); p=q['p'].item(); p['dk']=np.asarray(p.get('dk',np.zeros((TN,NA))),np.float32); p['dk'][a0:a1]+=th.reshape(a1-a0,NA); np.savez(dst,p=np.array(p,dtype=object),K=q['K'],k=k)
