from facelib import *
import warnings; warnings.filterwarnings('ignore')
SEED=107
W0=np.random.default_rng(SEED).normal(size=10)
P0=person(W0); X=M
def pose(blink=0,smile=0,jaw=0,brow=0,funnel=0,pucker=0,upper=0,gaze=(0,0),extra=None):
    V=P0.copy()
    for w,ks in((blink,('eyeBlink_L','eyeBlink_R')),(smile,('mouthSmile_L','mouthSmile_R','cheekSquint_L','cheekSquint_R')),(jaw,('jawOpen',)),(brow,('browInnerUp_L','browInnerUp_R','browOuterUp_L','browOuterUp_R')),(funnel,('mouthFunnel',)),(pucker,('mouthPucker',)),(upper,('mouthUpperUp_L','mouthUpperUp_R'))):
        if w: V+=w*sum(X[k].astype(float) for k in ks)
    if gaze!=(0,0):
        for a,b in((21451,23021),(23021,24591)): c=EC[a]; V[a:b]=(V[a:b]-c)@rot(gaze[0],-gaze[1]).T+c
    return V
EC={a:P0[a:b].mean(0) for a,b in((21451,22221),(23021,23791))}
for a,b in((21451,22221),(23021,23791)):       # centre of the ball: sphere fit
    q=P0[a:b]; A=np.c_[2*q,np.ones(len(q))]; s=np.linalg.lstsq(A,(q*q).sum(1),rcond=None)[0]; EC[a]=s[:3]
USE=F[(F.max(1)<24591)]; OCC=F[(F.max(1)<24591)]
# hair: lift the scalp a little
gx,gy,gz=G.T; ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def hairmask(p):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; line=9.4-.02*x**2.0-np.maximum(x-4.2,0)**1.6*.9; front=ss(-.35,.35,y-line)*ss(-9,-7,z+0*z); side=ss(4.6,5.6,x)*ss(5.2,3.6,z)*ss(-.6,.6,y-1.0+.0*z); back=ss(-1.,-2.5,z)*ss(-6.5,-4.5,y); ear=ss(1.1,1.7,np.sqrt((x-8.6)**2*.8+(y-1.6)**2*.35+(z+1.0)**2*.35)); return np.maximum(np.maximum(front,side),back)*np.where(x>6.6,ear,1)
rg=np.random.default_rng(2); HM=hairmask(G)*(np.arange(len(G))<11248); N0=vnorm(P0,F[F.max(1)<11248]); LIFT=HM*(.55+.10*np.sin(gx*3.1+gy*2)*np.sin(gz*2.7+gy*1.7)); 
def lifted(V,N): return V+N*LIFT[:,None]
KEY=np.array([-.72,.50,.50]); KEY/=np.linalg.norm(KEY); RIM=np.array([.90,.25,-.30]); RIM/=np.linalg.norm(RIM); FIL=np.array([.5,.1,.85]); FIL/=np.linalg.norm(FIL)
def cone(d,n,r,s): q=np.random.default_rng(s).normal(size=(n,3))*r+d; return q/np.linalg.norm(q,axis=1,keepdims=True)
def irr(V):
    N=vnorm(V,F); Vl=lifted(V,N); K,Rm,S=cone(KEY,40,.16,1),cone(RIM,24,.14,2),fib(160); f=lambda D:(visible(Vl,N,OCC,D)*np.clip(N@D.T,0,1).T).mean(0)
    v=visible(Vl,N,OCC,S)*np.clip(N@S.T,0,1).T; sky=np.array([.55,.7,1.])*(.6+.4*S[:,1:2])+np.array([.5,.35,.25])*np.clip(-S[:,1:2],0,1)*.6
    E=f(K)[:,None]*np.array([1.,.86,.70])*2.35+f(Rm)[:,None]*np.array([.45,.72,1.])*3.4+(v.T@sky)/160*4*.15; return E,N
def spread(E):       # light that wanders under the skin: red far, blue hardly
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=e[(e<9409).all(1)]; out=E.copy(); d=np.zeros(len(E)); np.add.at(d,e[:,0],1); np.add.at(d,e[:,1],1); d=np.maximum(d,1)
    for c,n in((0,14),(1,5),(2,2)):
        q=E[:,c].copy()
        for _ in range(n): s=np.zeros(len(q)); np.add.at(s,e[:,0],q[e[:,1]]); np.add.at(s,e[:,1],q[e[:,0]]); q=np.where(d>1,.5*q+.5*s/d,q)
        out[:9409,c]=q[:9409]
    return out
E1,N1=irr(pose()); Eb,_=irr(pose(blink=1)); Ej,_=irr(pose(jaw=.9,upper=.6))
lid=np.clip((X['eyeBlink_L']**2+X['eyeBlink_R']**2).sum(1)**.5/.5,0,1)[:,None]; E=E1*(1-lid)+Eb*lid; ins=np.zeros((len(G),1)); ins[11248:13294]=1; ins[14062:21451]=1; lipin=np.clip((X['jawOpen']**2).sum(1)**.5/2.,0,1)[:,None]*0; E=E*(1-ins)+Ej*ins; E[17039:21451]=E[17039:21451]*1.6+np.array([.42,.40,.40]); E[11248:13294]+=.05; E[13294:14062]=E[13294:14062]*.5+np.array([.50,.42,.38]); E[14062:17039]=E[14062:17039]*1.5+.12; EIR=spread(E)
def seg(p,A,B): d=B-A; t=np.clip(((p-A)@d)/(d@d),0,1); return np.linalg.norm(p-A-t[...,None]*d,axis=-1),t
def inpoly(p,q):
    c=np.zeros(p.shape[:-1],bool); n=len(q)
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; m=((a[1]>p[...,1])!=(b[1]>p[...,1]))&(p[...,0]<(b[0]-a[0])*(p[...,1]-a[1])/(b[1]-a[1]+1e-9)+a[0]); c^=m
    dist=np.min([seg(p,q[i],q[(i+1)%n])[0] for i in range(n)],0); return np.where(c,-dist,dist)
def noise(p,f,s=0): q=p*f+s; return np.sin(q[...,0]*1.7+np.sin(q[...,1]*2.3+s))*np.sin(q[...,1]*1.9+np.sin(q[...,2]*2.1))*.5+np.sin(q[...,2]*2.7+q[...,0]*3.1)*.25
LIPS=G[LM][48:60,:2]*[1.02,1.]; mix=lambda a,b,t:a*(1-t[...,None])+np.array(b)*t[...,None]
def albedo(p,k):      # p: place in the average face, k: vertex number of a corner
    x,y,z=p[...,0],p[...,1],p[...,2]; a=np.broadcast_to(np.array([.60,.315,.19]),p.shape).copy(); g=lambda cx,cy,r:np.exp(-((np.abs(x)-cx)**2+(y-cy)**2)/r**2)
    red=np.clip(.55*g(4.4,-.2,1.9)+.5*g(0,.3,1.1)+.25*g(0,-7,1.6)+.5*(np.abs(x)>7.6),0,1); a*=1-red[...,None]*np.array([.04,.26,.26]); a*=1+.06*noise(p,1.9)[...,None]
    front=(z>6.5)&(k<9409); sh=(ss(1.4,.2,np.abs(y+5.4))*.0); d=inpoly(p[...,:2],LIPS); lip=ss(.16,-.10,d)*front; a=mix(a,[.46,.135,.125],lip*.92); 
    for s in(-1,1):   # brows: short strokes along an arch
        pts=np.array([[1.35,5.05],[2.6,5.62],[4.1,5.75],[5.5,4.85]]); br=np.zeros_like(x)
        for i in range(3): dd,t=seg(np.stack([x*s,y],-1),pts[i],pts[i+1]); w=.40 if i==0 else(.36 if i==1 else .30-.16*t); br=np.maximum(br,ss(w,w*.45,dd))
        a=mix(a,[.035,.018,.013],np.clip(br*(1.05+.2*np.sin(x*s*13+y*9)),0,1)*.9*front)
    for q in(range(36,42),range(42,48)):   # the edge of the lids
        d=np.abs(inpoly(p[...,:2],G[LM][list(q),:2])); up=y>G[LM][list(q),1].mean()-.12; a=mix(a,[.03,.018,.015],np.where(up,ss(.20,.05,d),ss(.14,.02,d)*.5)*front)
    h=hairmask(p)*(k<11248); h=np.clip(h*(1+.25*noise(p,6.)),0,1); hc=np.array([.030,.018,.014])*(1+.55*noise(p*np.array([3.,1.2,1.2]),5.,1.))[...,None]; a=a*(1-h[...,None]*.97)+hc*h[...,None]*.97
    a=np.where(((k>=11248)&(k<13294))[...,None],np.array([.20,.045,.04]),a); a=np.where(((k>=13294)&(k<14062))[...,None],np.array([.55,.27,.19]),a); a=np.where(((k>=14062)&(k<17039))[...,None],np.array([.38,.11,.10]),a); a=np.where(((k>=17039)&(k<21451))[...,None],np.array([.80,.74,.62]),a); a=np.where((k>=25351)[...,None],np.array([.02,.013,.011]),a)
    return a,h,lip
def shade(Vp,fi,b,use,R=np.eye(3),iris=(.10,.30,.34),blank=False):      # -> linear colour
    t=use[np.maximum(fi,0)]; k=t[...,0]; p=lerp(G,fi,b,use); e=lerp(EIR,fi,b,use); n=lerp(N1,fi,b,use); n=n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9); a,h,lip=albedo(p,k)
    eye=((k>=21451)&(k<24591))
    for c0,(u,v) in((21451,(21451,23021)),(23021,(23021,24591))):
        m=(k>=u)&(k<v); q=lerp(P0,fi,b,use)-EC[c0]; an=np.arccos(np.clip(q[...,2]/(np.linalg.norm(q,axis=-1)+1e-9),-1,1)); th=np.arctan2(q[...,1],q[...,0]); ir=np.array(iris)*(1+.5*np.sin(th*17)*.5)[...,None]*(1.25-.9*ss(.34,.47,an))[...,None]; scl=np.array([.70,.64,.60]); col=np.where((an<.47)[...,None],ir,scl*(1-.35*ss(.75,1.1,an))[...,None]); col=np.where((an<.19)[...,None],.004,col); col=scl*np.ones_like(col)*.9 if blank else col; a=np.where(m[...,None],col,a)
    c=a*e
    def spec(L,r,f): H=L+np.array([0,0,1.]); H=H/np.linalg.norm(H); nh=np.clip(n@H,0,1); nl=np.clip(n@L,0,1); al=r**4; D=al/(np.pi*(nh*nh*(al-1)+1)**2); return D*nl*f
    occ=np.clip(e[...,1:2]*1.2,0,1); sk=np.where(eye,0,np.where(k<11248,1-.6*h,.0)); rough=.46-.13*lip; c=c+occ*(np.array([1.,.88,.75])*spec(KEY,rough,.040*3.3*sk)[...,None]+np.array([.5,.75,1.])*spec(RIM,.42,.06*3*sk)[...,None])
    return c,eye
def tone(c): c=np.clip(c,0,None)*1.25; return (1-np.exp(-c*1.5))**(1/2.2)*255
if __name__=="__main__":
    import sys; out=[]; W,H,A=512,352,3
    for y,p_,kw in((0,0,{}),(.38,0,dict(smile=.9)),(-.38,.08,dict(jaw=.55,upper=.3)),(0,-.05,dict(blink=1,smile=.5)),(.2,0,dict(funnel=1.,jaw=.25,brow=1)),(0,0,dict(jaw=.9,smile=.6,brow=.8))):
        V=pose(**kw); V=lifted(V,vnorm(V,F)); R=rot(y,p_); Q=(V-[0,0,0])@R.T; P=proj(Q,W*2,H*2,2*W/128*5.0*.86,0,.6); z,i,b=ras(P,USE,W*2,H*2); c,eye=shade(V,i,b,USE,R); c=np.where((i>=0)[...,None],c,np.array([.010,.018,.030])); c=np.clip(cv2.resize(c.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA),0,9); out.append(tone(c))
    im=np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]); cv2.imwrite('/tmp/ict/hi.png',im[...,::-1]); lo=np.vstack([np.hstack([cv2.resize(cv2.resize(o,(128,88),interpolation=cv2.INTER_AREA),(512,352),interpolation=0) for o in r]) for r in(out[:3],out[3:])]); cv2.imwrite('/tmp/ict/lo.png',lo[...,::-1])
