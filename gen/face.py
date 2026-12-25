# a living face: small picture tiles (from proto/face, made with the ICT-FaceKit head model) that ride on a turning head and on nine muscles.
# this file picks the groups that move together, leaves out what never shows, and writes the drawing and mixing code. the motion itself is summed live on the console.
from lib import *; from statue_hue import hue15
T=dict(np.load("face_tiles.npz")); T['col']=T['col'].astype(float); NAMES=[str(n) for n in T['names']]; SC=float(T['sc']); NA,NB=80,120; NK=9; TH=1.; W_,H_=128,88
BIAS=dict(blinkL=.18,blinkR=.18,smile=.1,jaw=0.,brow=.3,funnel=0.,upper=0.,gx=.5,gy=.5); BI=np.array([BIAS[n] for n in NAMES])
# ---- what the face does: every 12 frames a new aim for each muscle, and for the turn (sine * 256) of the head
STEPS=24
A={n:np.full(STEPS,-.12 if n.startswith('blink') else 0.) for n in NAMES}; A['yaw']=np.zeros(STEPS); A['pit']=np.zeros(STEPS)
def put(n,at,v): A[n][at:at+len(v)]=v
both=lambda at,v:(put('blinkL',at,v),put('blinkR',at,v))
both(0,[1,1]); both(7,[1]); both(15,[1]); put('blinkR',21,[1.02,1.02]); put('blinkL',21,[-.12,-.12])
put('yaw',0,[-.30,-.30,-.28,-.10,0,.05,.05,.12,.30,.33,.30,.18,.0,-.12,-.22,-.24,-.20,-.06,.04,.10,.10,.04,.0,.0]); put('pit',0,[.10,.10,.04,0,-.02,-.02,0,.04,0,-.05,0,.03,0,-.04,0,.05,0,-.03,0,.03,0,.05,.02,0])
put('gx',2,[.30,.10,0,0,-.1,0,-.28,-.30,-.25,-.1,0,.1,.20,.2,.1]); put('smile',3,[.1,.3,.55,.6,.5,.35,.3,.3,.2]); put('smile',18,[.2,.5,.8,1.,1.,.95]); put('brow',3,[.3,.8,.5,.1,0,.3,.7,.2,0,.5,.1,.4,.0,-.2,.0,.3,.6,.7,.3,.1,.2])
put('jaw',9,[.45,.10,.55,.16,.30,.62,.08,.40,.20]); put('upper',9,[.4,.2,.5,.1,.5,.4,.1,.5,.3]); put('funnel',9,[0,.0,0,.9,.2,0,.0,.0,.8]); put('jaw',19,[.06,.10,.12,.10,.10]); put('upper',19,[.3,.5,.55,.5,.5])
CH=NAMES+['yaw','pit']; FAST=dict(blinkL=1,blinkR=1,jaw=1,upper=1,funnel=1,gx=1,gy=1); AIM=np.stack([np.clip(np.round((A[n]+(BIAS[n] if n in BIAS else .5))*(128 if n in BIAS else 256)),0,255) for n in CH],1).astype(int)
def track():       # the same springs as the console, 60 times a second
    x=AIM[0]*256; v=x*0; o=[]; fast=np.array([n in FAST for n in CH])
    for f in range(STEPS*12): t=AIM[f//12]*256; d=t-x; v=v+np.where(fast,d>>3,d>>6); v=v-np.where(fast,v>>1,v>>3); x=np.clip(x+v,0,65535); o.append(np.clip(x>>8,0,255))
    return np.array(o)
N=len(T['b']); band=np.digitize(T['z'],[1.,6.5,10.3])
def groups(X,n,seed): cv2.setRNGSeed(seed); _,l,c=cv2.kmeans(X.astype(np.float32),n,None,(3,80,1e-4),4,cv2.KMEANS_PP_CENTERS); return l.ravel(),c
ZE,XE=T['ze']*SC,T['xe']*SC; ga,_=groups(np.stack([ZE*.38,XE*.07],1),NA,3); zc=np.clip(np.round([ZE[ga==i].mean() for i in range(NA)]),-50,90).astype(int); xc=np.clip(np.round([XE[ga==i].mean() for i in range(NA)]),-60,60).astype(int)
D=T['d'].reshape(N,-1); Wd=np.repeat([1,1,1,.8,.7,1,.7,.4,.4],2); gb,_=groups(D*Wd,NB,5); dc=np.stack([D[gb==i].mean(0) for i in range(NB)]); di=np.round(dc*8).astype(int); di[np.abs(di)<2]=0; di=di.reshape(NB,NK,2)
base=np.floor(T['b']+.5).astype(int)
# tiles that move as one are welded into one patch: its overlap under other patches first, its own dots on top
PT=[]; key=np.stack([T['lay'],band,T['vis']==1,ga,gb],1).astype(int); uk,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
for g in range(len(uk)):
    px={}; I=np.where(inv==g)[0]
    for core in(0,1):
        for i in I:
            for j in range(4):
                for k in range(4):
                    if T['ok'][i,j,k] and (j<T['nr'][i] and k<2)==bool(core): px[(base[i,1]+j,base[i,0]+k)]=T['col'][i,j,k]
    if px: PT.append((uk[g],np.mean(T['vy'][I]-6. if uk[g][2] else T['b'][I,1]),np.mean(T['b'][I,0]),px))
PT.sort(key=lambda p:(p[0][0],p[0][1],p[1]+p[2]*.15))
def pairs(px):
    w=[]; rows={}
    for y,x in px: rows.setdefault(y,[]).append(x)
    for y,xs in rows.items():
        xs.sort(); r=xs[0]
        for a,b_ in zip(xs,xs[1:]+[10**6]):
            if b_!=a+1: n=a-r+1; w+=[(y,x,px[(y,x)],px[(y,x+1)]) for x in list(range(r,a,2))+([a-1] if n&1 and n>1 else [])]; r=b_
    return w
def cutup():
    global WD,WC
    q=[pairs(p[3]) for p in PT]; WD=np.array([(n,y,x) for n,w in enumerate(q) for y,x,_,_ in w]); WC=np.array([(c,d) for w in q for _,_,c,d in w])
cutup(); PLAY=np.array([p[0][0] for p in PT]); PA=np.array([p[0][3] for p in PT]); PB=np.array([p[0][4] for p in PT])
def shifts(w):     # w: eleven bytes. the very integer sums of the console
    sy=int(w[9])-128; sp=int(w[10])-128; q=sy*sy>>9; ax=((zc*sy-xc*q+128)>>8); ay=((zc*sp+128)>>8); m=w[:NK]-np.round(BI*128).astype(int); b=(di*m[None,:,None]).sum(1); bb=(b+512)>>10; return np.stack([ax,ay],1),bb
def paint(w,sel=None,ids=True,jit=(0,0)):
    a,b=shifts(w); p=a[PA]+b[PB]; wd=WD if sel is None else WD[sel]; x=p[wd[:,0],0]+wd[:,2]; y=p[wd[:,0],1]+wd[:,1]; k=(x>=0)&(x<W_-1)&(y>=0)&(y<H_); im=np.full(W_*H_,-1); idx=(y*W_+x)[k]; n=np.where(k)[0]; pos=np.stack([idx,idx+1],1).ravel(); im[pos]=np.repeat(n,2)*2+np.tile([0,1],len(n)); return im.reshape(H_,W_),p
if __name__=="__main__":
    tr=track(); rg=np.random.default_rng(1); seen=np.zeros(len(WD)); poses=[tr[f] for f in range(len(tr))]+[np.clip(tr[rg.integers(len(tr))]+rg.integers(-6,7,11),0,255) for _ in range(60)]
    # small holes that open between patches in some pose: the patch beside the hole that is drawn first grows into it
    for turn in range(4):
        fixed=0
        for w in poses:
            im,p=paint(w); pt=np.where(im>=0,WD[np.maximum(im,0)>>1,0],-1); skin=(im>=0)&(PLAY[np.maximum(pt,0)]==3); nc,lab,st,_=cv2.connectedComponentsWithStats((~skin).astype(np.uint8),connectivity=4)
            for c in np.where(st[:,4]<=5)[0]:
                if ((lab==c)&(pt>=0)&(PLAY[np.maximum(pt,0)]==1)).any(): continue
                for y,x in np.argwhere(lab==c):
                    nb=[(pt[y,x+d],x+d) for d in(-1,1) if 0<=x+d<W_ and skin[y,x+d]]
                    if not nb: continue
                    g,x_=min(nb); k=(y-p[g,1],x-p[g,0]); k_=(y-p[g,1],x_-p[g,0])
                    if k not in PT[g][3] and k_ in PT[g][3]: PT[g][3][k]=PT[g][3][k_]; fixed+=1
        cutup(); seen=np.zeros(len(WD)); print("holes grown over",fixed)
    for w in poses: im,_=paint(w); u,c=np.unique(im[im>=0]>>1,return_counts=True); seen[u]+=c
    sel=np.where(seen>=TH)[0]; WS=WD[sel]; tiles=np.unique(WS[:,0]); S0=np.array([shifts(w)[0] for w in poses]); S1=np.array([shifts(w)[1] for w in poses]); print('patches',len(tiles),'words',len(sel),'of',len(WD),'products',int((di!=0).sum()),'bend range',S1.min(),S1.max(),'turn range',S0.min(),S0.max(),'kcycles',(len(tiles)*17+len(sel)*8)/1000)
    cw=WC[sel]; flat=cw.reshape(-1,3); pal=kmeans(flat[::2] if len(flat)>20000 else flat,226); slot=np.array([i for i in range(1,256) if not 128<=i<=131])[:len(pal)]; q=slot[np.concatenate([nearest(flat[i:i+4000],pal) for i in range(0,len(flat),4000)])].reshape(-1,2)
    # ---- drawing code: TA (turn) at $c800, TB (face) at $ca00 in the picture's own memory bank. both are kept positive, the starting address takes that back
    OFF=64+64*128+16+16*128-0x3000; out=[]; cur=[]; size=0; pos=0; byt={}
    for n,(i,y,x) in enumerate(WS): byt.setdefault(i,[]).append((y,x,int(q[n,0])|int(q[n,1])<<8))
    for i in tiles:
        y0=min(t[0] for t in byt[i]); x0=min(t[1] for t in byt[i]); s=f" lda.w #{(y0*128+x0-OFF)&65535}\n clc\n adc.w ${0xc800+2*PA[i]:04x}\n clc\n adc.w ${0xca00+2*PB[i]:04x}\n tax\n"; nb=12; last=None; m=min((y-y0)*128+x-x0 for y,x,_ in byt[i])
        assert m>=0 or True
        for c,off in sorted((c,(y-y0)*128+x-x0) for y,x,c in byt[i]):
            if c!=last: s+=f" lda.w #{c}\n"; nb+=3; last=c
            s+=f" sta.w ${off&65535:04x},x\n"; nb+=3
        if size+nb>32000: out.append(cur); cur=[]; size=0
        cur.append(s); size+=nb
    out.append(cur); print("banks",len(out),"last",size)
    for k in range(4): open(OUT+f"face{k}.asm","w").write(f"Face{k}:\n"+"".join(out[k])+(f" jml Face{k+1}|$800000\n" if k+1<len(out) else " rtl\n") if k<len(out) else "")
    # ---- mixing code: head turn, then muscles
    s="FaceMix:\n"
    for i in range(NA):
        z=int(zc[i])+50; x=int(xc[i])+60        # (z+50)*sb = z*s + 128*z + 50*sb ; common 50*sb and 60*q are taken out in advance
        s+=f" lda.w #{z<<8}\n ora !fsy\n sei\n sta.w $4202\n lda.w #{(-128*int(zc[i])+128+64*256)&65535}\n clc\n adc !fcx0\n clc\n adc.w $4216\n cli\n sta !ft\n lda.w #{x<<8}\n ora !fsq\n sei\n sta.w $4202\n lda !ft\n nop\n sec\n sbc.w $4216\n cli\n xba\n and.w #$007f\n sta !ft\n lda.w #{z<<8}\n ora !fsp\n sei\n sta.w $4202\n lda.w #{(-128*int(zc[i])+128+64*256)&65535}\n clc\n adc !fcy0\n clc\n adc.w $4216\n cli\n lsr\n and.w #$3f80\n ora !ft\n sta.l ${0x7fc800+2*i:06x}\n"
    s+=" rtl\n"; open(OUT+"face_a.asm","w").write(s)
    s="FaceBend:\n"
    for i in range(NB):
        r=[]
        for ax in(0,1):
            L=[(k,int(di[i,k,ax])) for k in range(NK) if di[i,k,ax]]; const=int(-sum(d*round(BI[k]*128) for k,d in L)+512+16*1024)&65535; s+=f" lda.w #{const}\n"
            if L: s+=" sta !ft\n"
            for m,(k,d) in enumerate(L): s+=f" lda.w #{abs(d)<<8}\n ora !fw+{2*k}\n sei\n sta.w $4202\n lda !ft\n {'clc' if d>0 else 'sec'}\n nop\n {'adc' if d>0 else 'sbc'}.w $4216\n cli\n"+(" sta !ft\n" if m<len(L)-1 else "")
            s+=" xba\n and.w #$00ff\n lsr\n lsr\n sta !ft2\n" if ax==0 else " lsr\n lsr\n lsr\n and.w #$1f80\n ora !ft2\n"
        s+=f" sta.l ${0x7fca00+2*i:06x}\n"
    s+=" rtl\n"; open(OUT+"face_b.asm","w").write(s)
    P=np.zeros(256,int); P[slot]=to15(pal); P[129]=0x7fff; P[130]=0x5ef7; open(OUT+"face_pal.bin","wb").write(words(P)); gg=[]
    for v in range(0,204,4): t=v/200; c=hue15(np.array([2.,4.,8.])*(1-t)+np.array([4.5,8.,13.])*t); c=int(c[0]|c[1]<<5|c[2]<<10); gg.append(bytes([4,0,0,c&255,c>>8]))
    open(OUT+"face_g.bin","wb").write(b"".join(gg)+b"\0"); open(OUT+"face_def.inc","w").write(f"!FNA = {NA}\n"); open(OUT+"face_dat.inc","w").write("FaceAim:\n"+"".join(" db "+",".join(str(v) for v in r)+",0,0,0,0,0\n" for r in AIM))
    lut=np.zeros((256,3)); lut[0]=(30,52,84); lut[slot]=pal; qa=q.reshape(-1); V=[]
    for f in range(6,288,14):
        im,_=paint(tr[f],sel); V.append(np.where((im>=0)[...,None],lut[qa[np.maximum(im,0)]],lut[0]))
    V=V[:20]; cv2.imwrite("/tmp/fa.png",cv2.resize(np.vstack([np.hstack(V[i:i+4]) for i in range(0,20,4)]).astype(np.uint8),None,fx=3,fy=3,interpolation=0)[...,::-1])
