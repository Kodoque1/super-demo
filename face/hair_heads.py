# pictures of the head for a list of poses: fixed lamps, shoulders stay, neck twists. saved as linear colour at 128 x 88
import os,sys; os.environ['SEED']='3'
import hair_shade as sh2; from hair_shade import *
S_=1.92; CY0=-.2; UP=np.array([0,1.,.25])
LH,RH=KEY,RIM; VD=np.array([0,0,1.])
def hairshade(T,n,tint=0.,occ=1.):      # threads along T on a round lock with normal n: Kajiya-Kay with two shifted highlights, warm lamp left, cold lamp right behind
    nm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); T=nm(T); tint=np.asarray(tint)[...,None]; o=np.zeros(np.broadcast(T,n).shape); base=np.array([.050,.018,.0075])*(1+.9*tint)
    for L,col,wr in((KEY,np.array([1.,.86,.70])*2.3,.35),(RIM,np.array([.50,.74,1.])*2.6,.0)):
        H=nm(L+VD); df=np.sqrt(np.clip(1-(T@L)**2,0,1)); nl=np.clip((n@L+wr)/(1+wr),0,1); s=lambda sh,p:np.clip(1-((nm(T+n*sh)@H))**2,0,1)**(p/2)
        o+=(base*(df*nl)[...,None]+(np.array([.34,.30,.26])*s(-.10,70)[...,None]+np.array([.42,.17,.06])*(1+tint)*s(.16,22)[...,None])*(nl**.6)[...,None])*col
    return (o+base*.10)*np.asarray(occ)[...,None]
def bend(V,y,p,r,by=0.):      # full turn above the chin line, none at the shoulders
    t=np.clip((V[:,1]+17.)/9.,0,1); t=t*t*(3-2*t); piv=np.array([0,-9.,-1.5]); o=np.empty_like(V); q=V-piv
    for lv in range(17): m=np.abs(t-lv/16)<=1/32+1e-6; o[m]=q[m]@rot(y*lv/16,p*lv/16,r*lv/16).T
    return o@rot(by,0).T+piv
def irr2(V,R):
    N=vnorm(V,F); K,Rm,S=cone(KEY,40,.16,1),cone(RIM,24,.14,2),fib(90); f=lambda D:(visible(V,N,OCC,D)*np.clip(N@D.T,0,1).T).mean(0); v=visible(V,N,OCC,S)*np.clip(N@S.T,0,1).T; sky=np.array([.55,.7,1.])*(.6+.4*S[:,1:2])+np.array([.5,.35,.25])*np.clip(-S[:,1:2],0,1)*.6
    return f(K)[:,None]*np.array([1.,.86,.70])*2.35+f(Rm)[:,None]*np.array([.45,.72,1.])*3.4+(v.T@sky)/90*4*.15,N
P00=sh2.P0.copy(); HMU=HM*(G[:,1]>-8.5)
def head(by,y,p,r,blink=0.,smile=.22):
    sh2.P0=P00; V0=pose(blink=blink,smile=smile); V0=V0+N0*(HMU*1.0)[:,None]; V=bend(V0,y,p,r,by); E,N=irr2(V,None); E=spread(E); W,H,A=128,88,6; P=proj(V,W*A,H*A,S_*A,0,CY0); z,i,b=ras(P,USE,W*A,H*A)
    sh2.EIR=E.astype(np.float32); sh2.N1=N; sh2.P0=V0; RR=rot(by,0)@rot(y,p,r); c,eye=shade(V,i,b,USE,RR); q=lerp(G,i,b,USE); k=USE[np.maximum(i,0)][...,0]
    h=hairmask(q)*(k<11248)*(q[...,1]>-8.5); Rm_=RR; n0=lerp(N0,i,b,USE); n0/=np.linalg.norm(n0,axis=-1,keepdims=True)+1e-9; u=UP/np.linalg.norm(UP); T0=-(u-n0*(n0@u)[...,None]); ph=np.arctan2(n0[...,0],n0[...,2]+.2); nz=np.sin(ph*61+2*np.sin(ph*17))*.5+np.sin(ph*23+1.)*.35; TT=T0/(np.linalg.norm(T0,axis=-1,keepdims=True)+1e-9)@Rm_.T; nw=n0@Rm_.T; nm=lambda v:np.array(v)/np.linalg.norm(v); sq=lambda x:np.sqrt(np.clip(1-x*x,0,1)); lv=20*sq(TT@KEY)+24*sq(TT@nm(KEY+VD))**60+9*sq(TT@nm(RIM+VD*.6))**40+7*(nw@nm([-.4,.7,.6]))-8+7*nz; part=np.exp(-(q[...,0]/.16)**2)*(q[...,2]>2.)*(q[...,1]>9); lv=np.clip(lv-14*part,2,62); top=(q[...,1]<-15.8+.12*np.abs(q[...,0])*(1.2))&(k<11248); n=lerp(N,i,b,USE); c=np.where(top[...,None],np.array([.02,.035,.05])*(.4+1.6*np.clip(n@KEY,0,1))[...,None]+np.array([.05,.08,.10])*np.clip(n@RIM,0,1)[...,None]**2,c)
    m=(i>=0); f=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); al=f(m); ah=f(m&(h>.5)); return f(np.where((m&(h<=.5))[...,None],c,0))/np.maximum(f(m&(h<=.5)),.02)[...,None],al,np.where(ah>al*.5,f(np.where(h>.5,lv,0)*m)/np.maximum(ah,.02),0)
if __name__=="__main__":        # every pose the scene needs -> gen/hair_heads.npz
    here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here+"/../gen"); os.chdir(here+"/../gen"); import hair_model as M
    need=sorted({M.key(t) for t in M.TS}); need=need[:int(sys.argv[1])] if len(sys.argv)>1 else need; q=[head(*(np.array(k)*.08)) for k in need]; c,a,l=[np.stack([v[i] for v in q]) for i in range(3)]; a=a>.5; h_=a&(l>0)
    np.savez_compressed(sys.argv[2] if len(sys.argv)>2 else "hair_heads.npz",poses=np.array(need,np.int16),skin=np.round(np.clip(M.tone(c),0,255)).astype(np.uint8)*(a&~h_)[...,None],inside=a,level=np.where(h_,np.clip(l,1,62),0).astype(np.uint8))
