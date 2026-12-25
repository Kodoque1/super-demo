# the round glass around the wine: pictures of the empty glass, tables for walking its depth, shades, palette
import numpy as np,cv2
from wine_model import YM,YT,YB,HW,rad,hand,floor_
from scipy.ndimage import distance_transform_edt as edt
CYC=47.; NC=24; NSTEP=9; HB=0x4000
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def camq(q): return np.radians(16+20*q),np.radians(-8+62*q**1.15)       # along its path: how steep, how far around
yy,xx=np.mgrid[0:88,0:128]+.5; X=xx-64
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
WIN2=[(unit([.42,.62,.60]),.085,1.),(unit([-.55,.30,.75]),.05,.9),(unit([.95,.10,.45]),.08,.7)]
WIN=[(unit([-.75,-.50,.45]),.150,1.0),(unit([.80,-.35,.30]),.075,.55),(unit([-.1,.75,.65]),.12,.5)]
def env(r,W=WIN,k=.35):
    e=.05+.10*np.clip(r[...,2],0,1)
    for d,s,g in W: e=e+g*np.clip(((r@d)-(1-s))/(s*k),0,1)
    return e
def glass(th,ps):
    ct,st,cp,sp=np.cos(th),np.sin(th),np.cos(ps),np.sin(ps); ys=np.linspace(YT,YB,260); rs=rad(ys); stt=max(st,.02)
    Dy=((ys[:,None,None]-YM)*ct-(yy-CYC)[None])/stt; q=X[None]**2+Dy**2-(rs**2)[:,None,None]; ch=(q[1:]<0)!=(q[:-1]<0); Dm=(Dy[1:]+Dy[:-1])/2; ym=((ys[1:]+ys[:-1])/2)[:,None,None]*np.ones_like(Dm); fr_=np.where(ch,Dm,1e9).argmin(0); bk_=np.where(ch,Dm,-1e9).argmax(0); any_=ch.any(0); two=ch.sum(0)>1; tk=lambda A,i:np.take_along_axis(A,i[None],0)[0]; Df=tk(Dm,fr_); Db=tk(Dm,bk_); yf=np.where(any_,tk(ym,fr_),np.nan); yb=np.where(two,tk(ym,bk_),np.nan)
    ins=np.zeros((88,128),bool); top=(YT-YM)*ct+CYC
    for y in np.arange(YT,YB+.01,.25):
        r=float(rad(y)); c=(y-YM)*ct+CYC
        if r>.6: ins|=(X/r)**2+((yy-c)/max(r*st,.5))**2<1
    G=np.zeros((88,128))
    for D_,Y_,g in((Df,yf,1.),(np.where(np.isnan(yb),Df,Db),np.where(np.isnan(yb)&(Df>0),yf,yb),.35)):
        ok=~np.isnan(Y_); y=np.where(ok,Y_,YM); r=np.maximum(rad(y),1); dr=(rad(y+.5)-rad(y-.5)); D=np.where(ok,D_,0); n=np.stack([X/r,D/r,dr],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); n=n if g==1. else -n
        v=np.array([0,-ct,st]); nv=n@v; c=np.clip(nv,0,1); rf=2*nv[...,None]*n-v; w=np.stack([rf[...,0]*cp+rf[...,1]*sp,-rf[...,0]*sp+rf[...,1]*cp,rf[...,2]],-1); F=.05+.95*(1-c)**4; use=nv>0 if g==1. else ok; G+=np.where(ok&ins&use,(env(w) if g==1. else np.maximum(env(w)-.17,0))*np.minimum(F*2.6,1)*g,0)
    G=cv2.GaussianBlur(G,(0,0),.45); u8=ins.astype(np.uint8); K=np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8); edge=(cv2.dilate(u8,K)>0)&~ins; side=np.abs(X)/HW
    G[edge]=(.16+.30*np.clip(side,0,1)*(X<0)+.16*np.clip(side,0,1))[edge]
    rr=float(rad(YT)); q=np.sqrt((X/rr)**2+((yy-top)/max(rr*st,.6))**2); w=1/np.maximum(np.hypot(X/rr**2,(yy-top)/max(rr*st,.6)**2)/np.maximum(q,1e-3),1e-3); ring=np.abs(q-1)*w; fr=yy>top; a=np.clip(1.25-ring,0,1)*np.where(fr,.62,.34)*(.55+.45*np.exp(-((X/rr+.45)**2)/.15)+.25*np.exp(-((X/rr-.75)**2)/.03)); G=np.maximum(G,a)
    bot=(YB-YM)*ct+CYC; stem=(np.abs(X)<3.0+np.maximum(0,(bot+3-yy))*.9)&(yy>bot-.5)&~ins; G[stem]=(.05+.30*np.exp(-((X+1.4)**2)/.7)+.12*np.exp(-((X-2.2)**2)/.5))[stem]
    vis=ins|edge|stem|(a>.05); return np.where(vis,np.abs(G[...,None]-LV).argmin(-1),0),ins
LV=np.array([0,.035,.08,.16,.29,.50,.85]); AIR=[0,0x9d,0xa0,0xbd,0xc0,0xdd,0xe0]
def body():                      # wine through the glass, one picture for all cameras
    ps=.5; th=np.radians(20); lx=X/HW; ly=((yy-CYC)/np.cos(th))/34; b=.20+.62*np.exp(-((lx-.30)**2+(ly-.52)**2)/.17)+.35*np.exp(-((lx+.62)**2+(ly-.42)**2)/.03); ins=glass(th,ps)[1]; de=edt(ins); b=b*(1-.45*np.exp(-de/2.2)); return (1+np.clip(b*10,0,9.99)).astype(np.uint8)
def empty(th,ps):                # the glass with a skin of wine where the wine has been, as numbers of colours; and what lies inside
    g,ins=glass(th,ps); C=np.array(AIR)[g].astype(np.uint8); X_=np.arange(128)[None]-63.5; Y_=np.arange(88)[:,None]*np.ones((1,128)); t=ins&((Y_-(CYC+1.6*np.cos(th)))/np.sin(th)>-np.sqrt(np.clip(1-(X_/HW)**2,0,1))*HW); C[t]=(C[t]&0x60)|0x9f; return C,ins
GAIN=1.3
def surf(th,ps):                 # shade for every slope: 32 across x 32 in depth. the lights stay with the camera, so the shine wanders over the waves
    ct,st,cp,sp=np.cos(th),np.sin(th),np.cos(ps),np.sin(ps); s=(np.arange(32)-15.5)/8; d=(np.arange(32)-15.5)/12; S,D=np.meshgrid(s,d,indexing='ij'); n=np.stack([S,D,np.ones_like(S)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    m=n@np.array([[cp,-sp,0],[sp,cp,0],[0,0,1.]]).T; v=np.array([0,-ct,st]); c=np.clip(m@v,0,1); r=2*(m@v)[...,None]*m-v; F=.10+.90*(1-c)**2.5; gl=lambda w,o:np.clip((r@unit(w)-o)/(1-o),0,1)**1.5
    e=.03+.26*np.clip(m@unit([-.5,-.35,.75]),0,1)**2+1.3*F*(2.6*gl([-.50,.62,.60],.82)+1.5*gl([.62,.45,.55],.86)+.25*np.clip(r[...,2],0,1)); return (13+np.clip(e*15,0,15.99)).astype(np.uint8)
SH=np.zeros((32,3))
for i in range(10): t=i/9; SH[1+i]=np.array([.035,.000,.004])*(1-t)+np.array([.62,.010,.022])*t
SH[11]=[.30,.012,.030]; SH[12]=[.52,.030,.055]; M_=np.array([.36,.009,.024])
for i in range(16): t=i/15; SH[13+i]=(np.array([.050,.001,.007])*(1-t/.55)+M_*(t/.55)) if t<.55 else (lambda u:np.array([.36+.64*u,.009+.55*u**2.4,.024+.46*u**2.4]))((t-.55)/.45)
SH[30]=[.72,.10,.12]
LW=np.array([0,.045,.12,.27])[:,None]*np.array([.80,.92,1.05]); tone=lambda c:(1-np.exp(-np.asarray(c)*1.7))**(1/1.9)*255
c15=lambda c:(lambda v:v[...,0]|v[...,1]<<5|v[...,2]<<10)(np.clip(np.asarray(c)/8,0,31).astype(int))
def palette():
    P=np.zeros(256,int); P[:128]=c15(tone(SH[None]+LW[:,None])).reshape(128); la=(tone(LV[:,None]*np.array([.80,.92,1.05]))*.75)
    for g in range(1,7): P[AIR[g]&127]=c15(la[g])
    for l,g in enumerate((0,2,4,6)): P[31+32*l]=c15(np.minimum(la[g]+np.array([56,8,16]),255))
    P[0]=0; return P
def cams(): return [camq(i/(NC-1)) for i in range(NC)]
cols=np.arange(22,106,2); ncol=len(cols)
def steps():
    o=[]
    for c in cols: Xc=c+1-64; C=np.sqrt(HW*HW-Xc*Xc); n=2+int(2*C*NSTEP/84); o.append([(Xc,C-2*C*k/n) for k in range(n+1)])
    return o
NP=47; NR=21                     # the surface as a table: 21 rows, 4 dots apart in depth, of 47 places, 2 dots apart
def lists(th,ps):                # for every column and depth: where to look in the table, and rows
    ct,st,cp,sp=np.cos(th),np.sin(th),np.cos(ps),np.sin(ps); Yl=[];Of=[];Fl=[];Tl=[]
    for col in steps():
        for Xc,D in col:
            x=Xc*cp+D*sp; z=-Xc*sp+D*cp; r=min(np.hypot(Xc,D),HW-.01); Yl.append((int(np.clip(round(z/4)+10,0,NR-1)),int(np.clip(round(x/2)+23,3,43)))); Of.append(int(round((-D*st+CYC)*16))+7-HB); Fl.append(int(round((float(floor_(r))-.6-YM)*ct*16))+HB)
            yt=-99. if r<=HW*.8 else YM-(YM-YT)*np.sqrt(max(0,1-r/HW)/.2); Tl.append(int(round((yt-YM)*ct*16))+HB)
    return Yl,Of,Fl,Tl
def backdrop(th):                # wall and table, 5 bits a colour: bands of (lines, r, g, b)
    hor=150-95*np.sin(th); o=[]; y=24
    f=lambda y:(np.array([.012,.017,.030])*(1-(y-24)/176)+np.array([.030,.024,.026])*((y-24)/176)) if y<hor else (np.array([.085,.040,.022])*(1-min((y-hor)/110,1))+np.array([.030,.012,.010])*min((y-hor)/110,1))
    while y<200:
        e=min(y+6,200); 
        if y<hor<e: e=int(np.ceil(hor))
        o.append((e-y,)+tuple(int(v) for v in np.clip(tone(f((y+e)/2-.01 if e<=hor or y>=hor else y))/8,0,31))); y=e
    return o
