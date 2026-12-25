# the ball in the fire: polished metal. its picture is fixed, its 105 colours are not: every colour stands for a patch of the ball that faces one way. for every new picture of the fire the console
# looks at 64 places around the ball (how bright, from which side), then gives every patch its share of that light and what the patch mirrors: the dot of the fire that it looks at
import numpy as np
from scipy.cluster.vq import kmeans2
Z=256/108.; R=28.; RD=R/Z; W63=31.5
y,x=np.mgrid[:64,:64]; NX,NY=(x-31.5)/R,(y-31.5)/R; RHO=np.hypot(NX,NY); DISC=RHO<1; NZ=np.sqrt(np.clip(1-RHO**2,0,1))
AGE=np.arange(128); HEAT=np.interp(AGE,[0,6,12,18,24,29,34,45,60,64,127],[1.,.95,.80,.52,.26,.11,.06,.04,.015,0,0]); H31=np.round(HEAT*31).astype(int)
NL=16; TH=np.arange(NL)*2*np.pi/NL; RINGS=(1.14,1.45,1.9,2.5); OFF=33
SPOT=[[(int(round(np.cos(t)*RD*r)),int(round(np.sin(t)*RD*r))) for r in RINGS] for t in TH]; CX=np.round(np.cos(TH)*16).astype(int); CY=np.round(np.sin(TH)*16).astype(int)
FRONT=[(0,0),(-5,0),(5,0),(0,-5),(0,5),(-4,-4),(4,4),(4,-4),(-4,4)]
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
MCL=[0,.40,.62,.85,1.1]                                # how strongly a patch mirrors
def harmonics(r):                                       # a wide soft light on a slanted patch: its even part and its part from one side
    d=np.linspace(0,2*np.pi,256,endpoint=False); k=np.clip((.97*r*np.cos(d)+.12*np.sqrt(max(0,1-r*r))+.15)/1.15,0,1)**1.5; return k.mean(),2*(k*np.cos(d)).mean()
def lin(c): return np.asarray(c,float)
def heatcol(w): w=np.asarray(w,float)[...,None]; return w*w/(w+.10)*np.array([2.1,0,0])+w**1.65*np.array([0,.80,0])+w**2.8*np.array([0,0,.26])
def colour(b,w):  # 0..1 cool light of the room, light of the fire -> 5 bits a channel
    c=((.007+.075*b**1.6)[...,None]*np.array([.62,.76,1.25])+(np.maximum(b-.9,0)*1.2)[...,None]*np.array([.7,.8,1.]))*np.exp(-2.2*w/W63)[...,None]+heatcol(w/W63); return np.clip(np.round((1-np.exp(-c*1.9))**(1/1.9)*31),0,31).astype(int)
SEED=(9,0)      # of the cuts tried, the one whose seams between tiles show least
def patches():
    t=np.clip((RHO-.50)/.50,0,1); rr=RD*(1.07+(1-t)**1.3*1.70); c,s=NX/np.maximum(RHO,1e-3),NY/np.maximum(RHO,1e-3); mw=np.clip((RHO-.42)/.2,0,1)*(.35+.65*np.clip((RHO-.55)/.42,0,1)**1.8)*1.1
    room=np.clip(.16+.55*np.clip(-NY*.62-NX*.42+NZ*.45,0,1)**2,0,.8); room=np.where(((NX+.34)/.13)**2+((NY+.50)/.09)**2<1,1.,room)
    F=np.stack([NX*2.4,NY*2.4,mw*c*rr/RD*2.9,mw*s*rr/RD*2.9,mw*1.6,room*2.2],-1); tl=[(r,q) for r in range(8) for q in range(8) if DISC[8*r:8*r+8,8*q:8*q+8].any()]; np.random.seed(3)
    ctr=np.array([[NX[8*r:8*r+8,8*q:8*q+8][DISC[8*r:8*r+8,8*q:8*q+8]].mean(),NY[8*r:8*r+8,8*q:8*q+8][DISC[8*r:8*r+8,8*q:8*q+8]].mean()] for r,q in tl]); cnt=np.array([DISC[8*r:8*r+8,8*q:8*q+8].sum() for r,q in tl]); _,pl=kmeans2(np.repeat(ctr,cnt//4+1,0),7,iter=50,minit='++',seed=SEED[0]); first=np.r_[0,np.cumsum(cnt//4+1)[:-1]]; pl=pl[first]
    I=[];G=[]
    for p in range(7):
        ts=[tl[i] for i in range(len(tl)) if pl[i]==p]; m=np.zeros((64,64),bool)
        for r,q in ts: m[8*r:8*r+8,8*q:8*q+8]=DISC[8*r:8*r+8,8*q:8*q+8]
        ce,l=kmeans2(F[m],15,iter=60,minit='++',seed=p+1+10*SEED[1]); L=np.zeros((64,64),int); L[m]=l+1; dd=((F[m][:,None]-ce[None])**2).sum(-1); o2=np.argsort(dd,1)[:,:2]; d1,d2=np.sqrt(np.take_along_axis(dd,o2,1)).T; yy,xx=np.nonzero(m); mix=np.where(d1/(d1+d2+1e-9)>.28+.22*BAY[yy%4,xx%4],o2[:,1],o2[:,0]); Lm=np.zeros((64,64),int); Lm[m]=mix+1
        for g in range(15):
            k=m&(L==g+1)
            if not k.any(): G.append(None); continue
            r_=float(np.hypot(NX[k].mean(),NY[k].mean())); a0,a1=harmonics(min(r_,1)); mm=float(mw[k].mean()); w_=mw[k]+1e-6; dx=float((c[k]*rr[k]*w_).sum()/w_.sum()); dy=float((s[k]*rr[k]*w_).sum()/w_.sum())
            G.append(dict(s=int(np.clip(round(a0*11.2),0,15)),x=int(np.clip(round(NX[k].mean()/max(r_,1e-3)*a1/.447*10),-10,10)),y=int(np.clip(round(NY[k].mean()/max(r_,1e-3)*a1/.447*10),-10,10)),m=int(np.abs(np.array(MCL)-mm).argmin()),dx=int(round(dx)),dy=int(round(dy)),b=int(round(float(room[k].mean())*7)) if room[k].mean()<.95 else 7,n=int(k.sum())))
        I+=[((r,q,p+1),Lm[8*r:8*r+8,8*q:8*q+8]) for r,q in ts]
    return I,G
I_,G_=patches(); COL=np.array([[colour(np.array(b/7.),np.array(w/2.)) for w in range(128)] for b in range(8)])
HM=[np.round(HEAT*m*W63*256).astype(int) for m in MCL]
class Ball:      # the same whole numbers as the console: picture of the fire, 88 x 128 bytes -> 105 colours
    def __init__(s): s.tau=0
    def light(s,im,now,bx,by):
        g=lambda dx,dy:int(im[by+dy,bx+dx]); h=lambda v:0 if v==0 else int(H31[(now-v)&127]); L=[sum(h(g(*q)) for q in sp) for sp in SPOT]; fr=sum(h(v) for v in(g(*q) for q in FRONT) if v>=128); S=sum(L)+2*fr; X=sum(int(c)*l for c,l in zip(CX,L))>>4; Y=sum(int(c)*l for c,l in zip(CY,L))>>4
        d=S-s.tau; s.tau+=d>>5 if d>=0 else d>>7; glow=min(s.tau*6,0x0c00); o=[]                    # metal takes the heat quickly and gives it back slowly
        for q in G_:
            if q is None: o.append(0); continue
            v=g(q['dx'],q['dy']); w=(int(HM[q['m']][(now-v)&127]) if v and q['m'] else 0)+q['x']*(X>>1)+q['y']*(Y>>1)+q['s']*(S>>2)+glow; w=min(max(w,0),0x3fff)>>7; o.append(int(COL15[q['b'],w]))
        return np.array(o),S
COL15=COL[...,0]|COL[...,1]<<5|COL[...,2]<<10
def picture(c15): # for looking at it on the PC
    cols=np.stack([c15&31,c15>>5&31,c15>>10],-1)
    o=np.zeros((64,64,3)); 
    for (r,q,p),t in I_: o[8*r:8*r+8,8*q:8*q+8]=np.where(t[...,None]>0,cols[(p-1)*15+np.maximum(t,1)-1],0)
    return o/31*255
# ---------------- console code. direct page $0e00: small tables made anew for every picture; bank $7F: the picture; Y = its dot 33 up and left of the middle of the ball
FN,AC,SS,SX,SY,MX,JM,TAU,GL,T0=range(0,20,2); TX,TY,TSS=0x20+20,0x4a+20,0x60+0x14; ND=10; EM=0x0f00          # middle of the tables; embers: x y u v life
def code():
    o=[]; n=[0]; a=lambda t:o.extend(" "+l if not l.endswith(":") else l for l in t.strip("\n").split("\n")); d=lambda v:"$%02x"%v; off=lambda q:"$%04x"%((q[1]+OFF)*128+q[0]+OFF)
    def lab(): n[0]+=1; return f"Fq{n[0]}"
    age=lambda:f"eor.w #$ffff\nsec\nadc.b {d(FN)}\nand.w #$007f\nasl a\ntax"
    a("""FireLight:
phb
phd
pea $7f7f
plb
plb
lda.b $82
sec
sbc.w #33
xba
lsr a
clc
adc.b $80
sec
sbc.w #33
clc
adc.b $7a
tay
ldx.b $74
lda.w #$0e00
tcd""")
    a(f"stx.b {d(FN)}\nstz.b {d(SS)}\nstz.b {d(SX)}\nstz.b {d(SY)}\nstz.b {d(MX)}")
    for j,sp in enumerate(SPOT):       # light from sixteen sides
        a(f"stz.b {d(AC)}")
        for q in sp: l=lab(); a(f"lda.w {off(q)},y\nand.w #$00ff\nbeq {l}\n{age()}\nlda.l FbH|$800000,x\nclc\nadc.b {d(AC)}\nsta.b {d(AC)}\n{l}:")
        l=lab(); a(f"lda.b {d(AC)}\nclc\nadc.b {d(SS)}\nsta.b {d(SS)}\nlda.b {d(AC)}\ncmp.b {d(MX)}\nbcc {l}\nsta.b {d(MX)}\nldx.w #{8*j}\nstx.b {d(JM)}\n{l}:\nasl a\ntax")
        for c,t in((CX[j],SX),(CY[j],SY)):
            if c>0: a(f"lda.l (FbM{c})|$800000,x\nclc\nadc.b {d(t)}\nsta.b {d(t)}")
            if c<0: a(f"lda.b {d(t)}\nsec\nsbc.l (FbM{-c})|$800000,x\nsta.b {d(t)}")
    a(f"stz.b {d(AC)}")
    for q in FRONT: l=lab(); a(f"lda.w {off(q)},y\nand.w #$00ff\ncmp.w #$0080\nbcc {l}\n{age()}\nlda.l FbH|$800000,x\nclc\nadc.b {d(AC)}\nsta.b {d(AC)}\n{l}:")
    a(f"lda.b {d(AC)}\nasl a\nclc\nadc.b {d(SS)}\nsta.b {d(SS)}"); asr="cmp.w #$8000\nror a\n"; l,m,k=lab(),lab(),lab()
    a(f"sec\nsbc.b {d(TAU)}\nbmi {l}\n{'lsr a'+chr(10)}{'lsr a'+chr(10)}{'lsr a'+chr(10)}{'lsr a'+chr(10)}lsr a\nbra {m}\n{l}:\n{asr*7}{m}:\nclc\nadc.b {d(TAU)}\nsta.b {d(TAU)}\nasl a\nsta.b {d(T0)}\nasl a\nclc\nadc.b {d(T0)}\ncmp.w #$0c00\nbcc {k}\nlda.w #$0c00\n{k}:\nsta.b {d(TSS)}\nlda.b {d(SS)}\nlsr a\nlsr a\nsta.b {d(T0)}\nlda.b {d(TSS)}")
    ms=max(q['s'] for q in G_ if q)
    for i in range(1,ms+1): a(f"clc\nadc.b {d(T0)}\nsta.b {d(TSS+2*i)}")
    for t,b in((SX,TX),(SY,TY)):
        a(f"lda.b {d(t)}\n{asr*5}sta.b {d(T0)}\nstz.b {d(b)}")
        for i in range(1,11): a((f"clc\nadc.b {d(T0)}\n" if i>1 else "")+f"sta.b {d(b+2*i)}")
        a("lda.w #0")
        for i in range(1,11): a(f"sec\nsbc.b {d(T0)}\nsta.b {d(b-2*i)}")
    for i,q in enumerate(G_):           # every patch: what it mirrors, its share of the light from the side, from everywhere, its own heat
        if q is None: continue
        z,p,r=lab(),lab(),lab()
        if q['m']: a(f"lda.w {off((q['dx'],q['dy']))},y\nand.w #$00ff\nbeq {z}\n{age()}\nlda.l FbR{q['m']}|$800000,x\n{z}:\nclc\nadc.b {d(TX+2*q['x'])}")
        else: a(f"lda.b {d(TX+2*q['x'])}")
        a(f"clc\nadc.b {d(TY+2*q['y'])}\nclc\nadc.b {d(TSS+2*q['s'])}\nbpl {p}\nlda.w #0\n{p}:\ncmp.w #$4000\nbcc {r}\nlda.w #$3fff\n{r}:\nasl a\nasl a\nxba\nand.w #$00fe\ntax\nlda.l (FbC+{256*q['b']})|$800000,x\nsta.l $7e0500+{2*(128+16*(i//15+1)+1+i%15)}")
    # an ember where the flames touch the ball hardest
    l,m,k=lab(),lab(),lab()
    a(f"lda.b {d(MX)}\ncmp.w #44\nbcc {l}\nldx.w #0\n{m}:\nlda.l $7e0000+{EM+8},x\nbeq {k}\ntxa\nclc\nadc.w #10\ntax\ncpx.w #{10*ND}\nbne {m}\n{l}:\npld\nplb\nrtl\n{k}:\ntxy\nldx.b {d(JM)}\nlda.w #0\ntcd")
    a(f"phb\npea $7e7e\nplb\nplb\nlda.b $94\nclc\nadc.l FbE|$800000,x\nsta.w ${EM:04x},y\nlda.b $96\nclc\nadc.l (FbE+2)|$800000,x\nsta.w ${EM+2:04x},y\nlda.l (FbE+4)|$800000,x\nsta.w ${EM+4:04x},y\nlda.l (FbE+6)|$800000,x\nsta.w ${EM+6:04x},y\nlda.b $76\nand.w #$001f\nclc\nadc.w #36\nsta.w ${EM+8:04x},y\nplb\npld\nplb\nrtl"); a(f"print \"fire light ends \",pc")
    dw=lambda nm,v:o.append(nm+": dw "+",".join("$%04x"%(int(q)&65535) for q in v))
    dw("FbH",H31); [dw(f"FbM{c}",[c*l for l in range(125)]) for c in sorted(set(np.abs(np.r_[CX,CY]).tolist())-{0})]; [dw(f"FbR{m}",HM[m]) for m in range(1,5)]; dw("FbC",COL15.ravel()); dw("FbE",[v for t in TH for v in(np.cos(t)*RD*.95*256,np.sin(t)*RD*.95*256,np.cos(t)*150,np.sin(t)*110-60)])
    return "\n".join(o)+"\n"
def build():
    T=[k for k,_ in I_]; e=np.zeros((3,8,8),int); e[0,3:6,3:5]=4; e[0,3:5,3:6]=4; e[0,4,4]=5; e[1,3:5,3:5]=6; e[2,3:5,3:5]=7; t=[a for _,a in I_]+[np.zeros((8,8),int)]*(61-len(I_))+list(e); c5=lambda r,g,b:r|g<<5|b<<10
    pal=np.zeros(128,int); pal[4:8]=[c5(31,22,7),c5(31,31,20),c5(31,15,3),c5(22,7,2)]
    for i,q in enumerate(G_):
        if q: pal[16*(i//15+1)+1+i%15]=COL15[q['b'],0]
    return (t,T),pal,code()
defs=lambda:f"!FEMB = ${EM:04x}\n!FND = {ND}\n"
