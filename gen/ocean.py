# the sea: two sheets of waves from a storm spectrum (Tessendorf), stored so that the console only adds two words per point; colour tables for sunset light; the renderer code itself
from lib import *; import sys
NC=int(120); NJ=36; F=190.; HC=3.5; YH=26; PXW=2.2; MPH=40.; G=9.8
r_=np.linspace(1.055,1.15,NJ-1); ZJ=3.9*np.r_[1,np.cumprod(r_)]*(121.3/3.9/np.cumprod(r_)[-1])**(np.arange(NJ)/(NJ-1))
SUNC=68; sund=np.array([(SUNC-NC/2)*PXW/F,.075,1.]); sund/=np.linalg.norm(sund)
class Sheet:      # f(u+NU, w) = f(u, w+1): a row runs on into the next one, so the console never has to wrap a row
    def __init__(s,NU,NW,d,U,wd,sig,chop,cut,seed,spread):
        s.NU,s.NW,s.d=NU,NW,d; rg=np.random.default_rng(seed); m=np.fft.fftfreq(NU,1/NU); b=np.fft.fftfreq(NW,1/NW); M,B=np.meshgrid(m,b); s.kx=2*np.pi*(M+B/NW)/(NU*d); s.kz=2*np.pi*B/(NW*d); K=np.hypot(s.kx,s.kz)+1e-9; Lw=U*U/G; s.K=K
        P=np.exp(-1/(K*Lw)**2)/K**4*np.abs((s.kx*wd[0]+s.kz*wd[1])/K)**(2*spread)*np.exp(-(K*cut)**2); P[0,0]=0; H=(rg.normal(size=P.shape)+1j*rg.normal(size=P.shape))*np.sqrt(P); h=s.inv(H); q=sig/h.std(); H*=q; h*=q
        dx=s.inv(-1j*s.kx/K*H)*-chop; dz=s.inv(-1j*s.kz/K*H)*-chop; R=3; S=np.zeros((NW,NU)); C=np.zeros((NW,NU))
        for a in range(R):
            for c in range(R):
                u=np.arange(NU)+a/R; w=np.arange(NW)+c/R; hh,xx,zz=(s.sub(f,a/R,c/R) for f in(H,-1j*s.kx/K*H*-chop,-1j*s.kz/K*H*-chop)); U_,W_=np.meshgrid(u,w); ui=np.round(U_+xx/d).astype(int); wi=np.round(W_+zz/d).astype(int); n=ui//NU; np.add.at(S,((wi+n)%NW,ui%NU),hh); np.add.at(C,((wi+n)%NW,ui%NU),1)
        S=np.where(C==0,h,S/np.maximum(C,1)); s.H=s.fwd(S-S.mean())*np.exp(-(K*d*.55)**2)
    def inv(s,H): g=np.fft.ifft(H,axis=1)*np.exp(2j*np.pi*np.fft.fftfreq(s.NW,1/s.NW)[:,None]*np.arange(s.NU)[None]/(s.NW*s.NU)); return np.real(np.fft.ifft(g,axis=0))
    def fwd(s,h): g=np.fft.fft(h,axis=0)*np.exp(-2j*np.pi*np.fft.fftfreq(s.NW,1/s.NW)[:,None]*np.arange(s.NU)[None]/(s.NW*s.NU)); return np.fft.fft(g,axis=1)
    def sub(s,H,a,c): return s.inv(H*np.exp(1j*(s.kx*a*s.d+s.kz*c*s.d)))
    def mip(s,b,f=1):    # height, slope towards the viewer, slope sideways, all blurred by b metres; every f-th point
        H=s.H*np.exp(-(s.K*b)**2/2); return [s.inv(q*H) for q in(1,1j*s.kz,1j*s.kx)]
A=Sheet(256,240,.43,10.,(.35,.94),.82,1.25,.45,3,3); B=Sheet(128,120,.29,4.4,(-.55,.83),.17,1.0,.10,5,1)
def coarse(M,f): return [m[::f,::f] for m in M]
dzj=np.gradient(ZJ); foot=np.hypot(ZJ/F*PXW,dzj*.5)*.42; print("depths",np.round(ZJ,1))
# mip levels: A0 fine (4 banks), A1 A2 half resolution; B0..B3
MA=[(0.,1),(.55,2),(1.5,2)]; MB=[0.,.16,.40,1.2]; la=np.array([int(np.argmin([abs(max(f,.12)-max(m[0],.12)) for m in MA])) for f in foot]); la=np.maximum(la,(ZJ>14).astype(int)); lb=np.array([int(np.argmin([abs(np.log(max(f,.05)/max(m,.05))) for m in MB])) for f in foot]); print("mips",la,lb)
SA=.044; rg=np.random.default_rng(2); dith=lambda s:rg.random(s)
def pack(M,isA):
    h,sz,sx=M; n=lambda x:np.floor(x+dith(x.shape)).astype(int)
    if isA: H=np.clip(np.round(h*MPH)+100,0,199).astype(int); Z=np.clip(n(sz/SA+10.5-.5),0,21); L=np.clip(n((h+.9)/2.4*7-.5),0,6); return H*256+Z*8+L
    H=np.clip(np.round(h*MPH)+28,0,55).astype(int); Z=np.clip(n(sz/SA+5.-.5+0*sx),0,10); return H*256+Z*8
PA=[pack(coarse(A.mip(b),f),1) for b,f in MA]; PB=[pack(B.mip(b),0) for b in MB]; H0=128/MPH
bank=[]                                # every bank: 32 KB
def rows(P,start,n): W_=P.shape[0]; return words(P[(start+np.arange(n))%W_].ravel())
for k in range(4): bank.append(rows(PA[0],k*60-1,64))          # rows -1 .. 62 of a 60-row slice
for P in PA[1:]+PB: bank.append(rows(P,-4,128))                # rows -4 .. 123
open(OUT+"sea_w.bin","wb").write(b"".join(bank)); print("wave banks",len(bank))
# ---- light
def sky(d):
    e=np.clip(d[...,1:2],0,1); s=np.clip((d*sund).sum(-1),-1,1)[...,None]
    c=np.array([.95,.26,.06])*np.exp(-e*8.5)+np.array([.42,.09,.17])*np.exp(-((e-.16)/.12)**2)*.8+np.array([.03,.045,.17])*(1-np.exp(-e*5)); return c+np.array([1.,.42,.12])*np.exp((s-1)*26)*.85+np.array([1.,.75,.42])*np.exp((s-1)*900)*7
def shade(sx,sz,h,x,z):
    v=np.stack(np.broadcast_arrays(x,h-HC,z),-1).astype(float); r=np.linalg.norm(v,axis=-1,keepdims=True); v=v/r; n=np.stack(np.broadcast_arrays(-sx,1.,-sz),-1); n=n/np.linalg.norm(n,axis=-1,keepdims=True); c=np.clip(-(v*n).sum(-1,keepdims=True),.02,1); rf=v+2*c*n; rf[...,1]=np.abs(rf[...,1]); fr=.025+.975*(1-c)**5
    hh=np.broadcast_to(h,v.shape[:-1])[...,None]; zz=np.broadcast_to(sz,v.shape[:-1])[...,None]; deep=np.array([.006,.035,.065]); sss=np.array([.03,.40,.34])*np.clip((hh+.25)*.36,0,1)**1.4*np.clip(.35+zz*1.6,0,1.2)
    col=fr*sky(rf)+(1-fr)*(deep+sss); fog=1-np.exp(-(r/210)**1.6); return col*(1-fog)+sky(np.stack([v[...,0]/v[...,2],0*v[...,0]+.03,1+0*v[...,0]],-1)/np.hypot(1,v[...,0:1]/v[...,2:3]))*fog*.8
tone=lambda c:np.clip(1-np.exp(-c*1.35),0,1)**(1/1.75)
ZB=[0,3,6,10,16,25,37,53,99]; ZC=[1,4,8,13,20,30,44,60]; NG=9                    # column zones by distance from the sun's column; depth groups of 4 steps
q=np.arange(256); szq=((q>>3)-15.5+.0)*SA; hq=(np.minimum(q&7,6)+.5)/7*2.4-.9; T=np.zeros((8,NG,256,3))
gs=np.linspace(-.16,.16,9)
for zi in range(8):
    for g in range(NG):
        z=ZJ[g*4:g*4+4].mean(); x=ZC[zi]*PXW*z/F; T[zi,g]=np.mean([shade(np.full(256,s),szq+t,hq,x+sund[0]*z,z)*w for s,w in zip(gs,np.exp(-(gs/.09)**2)/np.exp(-(gs/.09)**2).mean()) for t in(-.02,.02)],0)
TT=tone(T)*255
# ---- a dry run of the renderer: which colours matter, what it looks like
XC=(np.arange(NC)-NC/2+.5)*PXW
def offs(j):
    a=la[j]; dA=.43*(1 if a==0 else 2); nA=256 if a==0 else 128; iu=np.floor(XC*ZJ[j]/F/dA+.5).astype(int); ib=np.floor(XC*ZJ[j]/F/.29+.5).astype(int); return iu,ib     # linear index: a step of one row is NU
zone=np.searchsorted(ZB,np.abs(np.arange(NC)-SUNC),side="right")-1
def render(t,cam=11.):
    Q=np.zeros((NJ,NC),int); hh=np.zeros((NJ,NC),int)
    for j in range(NJ):
        iu,ib=offs(j); a=la[j]; P=PA[a]; dA=.43*(1 if a==0 else 2); nu=P.shape[1]; w=int((ZJ[j]+(cam+6.5)*t)/dA); u=int(1.2*t/dA); I=(w*nu+u+iu)%(P.size); k=P.ravel()[I]; P2=PB[lb[j]]; w2=int((ZJ[j]+(cam+3.)*t)/.29); u2=int(-2*t/.29); k=k+P2.ravel()[(w2*128+u2+ib)%P2.size]; Q[j]=k&255; hh[j]=k>>8
    out=np.zeros((128,NC),int); jj=np.zeros((128,NC),int)-1; top=np.full(NC,128)
    for j in range(NJ):
        y=PROJ[j][hh[j]]
        for i in range(NC):
            if y[i]<top[i]: out[y[i]:top[i],i]=Q[j,i]; jj[y[i]:top[i],i]=j; top[i]=y[i]
    return out,jj
PROJ=[np.clip(np.round((YH+F*(HC-(np.arange(256)-128)/MPH)/ZJ[j])/2)*2,2,128).astype(int) for j in range(NJ)]
if __name__=="__main__":
    fr=[render(t) for t in np.arange(0,12,.9)]; w=np.zeros((8,NG,256))
    for o,jj in fr:
        m=jj>=0; np.add.at(w,(np.broadcast_to(zone,(128,NC))[m],jj[m]//4,o[m]),1)
    m=w>0; px=TT[m]; ww=w[m]; S=px[rg.choice(len(px),60000,p=ww/ww.sum())]; pal=kmeans(S,127); print("sea colours",len(pal))
    P8=np.full((8,NG,256),0); 
    for zi in range(8):
        for g in range(NG):
            for hi in range(32):       # neighbours in the table are drawn on neighbouring rows, so their errors should cancel
                e=np.zeros(3)
                for lo in range(8):
                    c=TT[zi,g,hi*8+min(lo,6)]+e*.7; k=int(((pal-np.clip(c,0,255))**2).sum(1).argmin()); e=np.clip(c-pal[k],-30,30); P8[zi,g,hi*8+lo]=k+1
    P8[...,7::8]=P8[...,6::8]
    np.savez("/tmp/sea.npz",P8=P8,pal=pal)
    def comp(t):
        o,jj=render(t); Y,X=np.mgrid[:160,:256]; oy=32; d=np.stack([(X-128)/F,(oy+YH-Y)/F,np.ones_like(X,float)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); im=tone(sky(d))*255; xi=np.clip(((X-128)/PXW+NC/2).astype(int),0,NC-1); yi=np.clip(Y-oy,0,127); jm=jj[yi,xi]; mm=(jm>=0)&(Y>=oy); qq=np.minimum(o[yi,xi]+(yi&1),255); im[mm]=pal[P8[zone[xi],np.maximum(jm,0)//4,qq]-1][mm]; return from15(to15(im))
    R=[comp(t) for t in(0,1.3,2.6,3.9,5.2,6.5)]
    cv2.imwrite("/tmp/oc.png",cv2.resize(np.vstack([np.hstack(R[i:i+2]) for i in(0,2,4)]).astype(np.uint8),None,fx=2.5,fy=2.5,interpolation=0)[...,::-1])
    # ---- tables for the console
    open(OUT+"sea_tab.bin","wb").write(b"".join(bytes(int(v)+1 for v in p) for p in PROJ)+P8.astype(np.uint8).tobytes())
    CH=40; ST=80
    dA=[.43 if la[j]==0 else .86 for j in range(NJ)]; za=[int(round(ZJ[j]/dA[j])) for j in range(NJ)]; zb=[int(round(ZJ[j]/.29)) for j in range(NJ)]; NB=[0]*NJ
    with open(OUT+"sea_dat.inc","w") as f:
        f.write(f"!NJ = {NJ}\n!NFINE = {int((la==0).sum())}\nSeaZa: dw "+",".join(str(v%(240 if la[j]==0 else 120)) for j,v in enumerate(za))+"\nSeaZb: dw "+",".join(str(v%120) for v in zb)+"\nSeaBa: dw "+",".join(str(0xbc if a==0 else 0x8a+a) for a in la)+"\n")
        open(OUT+"sea_col.inc","w").write("SeaCol: dw "+",".join(f"P2_{zone[c]}_{(c%CH)%3}" for c in range(NC))+"\nSeaCell: dw "+",".join(str(0x800+((c%CH)//3)*256) for c in range(NC))+"\n")
    cells=lambda c:0x800+((c%CH)//3)*256+((c%CH)%3)*ST
    for k in range(3):       # pass 1: add the two sheets for 36 depths x 40 columns
        with open(OUT+f"sea_p1{k}.asm","w") as f:
            f.write(f"SeaP1{k}:\n phb\n rep #$30\n clc\n")
            for j in range(NJ):
                f.write(f" sep #$20\n lda.w !sbk+{j}\n pha\n plb\n rep #$20\n ldy.w !sya+{j*2}\n ldx.w !sxb+{j*2}\n"); iu,ib=offs(j)
                pr=j<15 or 24<=j<34           # there, two columns see the same water
                for c in range(k*CH,(k+1)*CH):
                  if pr and c&1: f.write(f" sta.w ${cells(c)+j*2:04x}\n"); continue
                  f.write(f" lda.w ${(0x8000+2*iu[c])&0xffff:04x},y\n adc.l ${0xDC8000+lb[j]*0x10000+2*ib[c]:06x},x\n sta.w ${cells(c)+j*2:04x}\n")
            f.write(" plb\n rtl\n")
    with open(OUT+"sea_p2.asm","w") as f:   # pass 2: one column, front to back, only what rises above everything nearer
        for z in range(8):
            for v in range(3):
                b=v*ST; f.write(f"P2_{z}_{v}:\n sta.b ${b+74:02x}\n sep #$30\n ldx.w !vpx\n lda.w $3c00,x\n sta.b ${b+76:02x}\n ldy.b #$80\n")
                for j in range(NJ):
                    f.write(f" ldx.b ${b+j*2+1:02x}\n tya\n cmp.w ${0x8000+j*256:04x},x\n bcc +\n lda.w ${0x8000+j*256:04x},x\n sta.b ${b+72:02x}\n rep #$20\n ldx.b ${b+j*2:02x}\n lda.w ${0x8000+NJ*256+(z*NG+j//4)*256:04x},x\n- dey\n dey\n sta.b (${b+74:02x}),y\n cpy.b ${b+72:02x}\n bcs -\n sep #$20\n+\n")
                f.write(f" lda.b ${b+76:02x}\n sty.b ${b+76:02x}\n sta.b ${b+72:02x}\n cpy.b ${b+72:02x}\n beq +\n bcc +\n rep #$20\n lda.w #$0000\n- dey\n dey\n sta.b (${b+74:02x}),y\n cpy.b ${b+72:02x}\n bne -\n sep #$20\n+ lda.b ${b+76:02x}\n ldx.w !vpx\n sta.w $3c00,x\n rts\n")
    # ---- the sky: 16 sprites of 32x32 behind the waves, 7 palettes
    def noise(X,Y,s,seed):
        r=np.random.default_rng(seed); t=np.zeros(X.shape); a=1
        for i in range(5): g=cv2.GaussianBlur(r.random((40,40)).astype(np.float32),(0,0),.6); g=(g-g.mean())/g.std(); t+=a*cv2.remap(g,(X*s*2**i%38+.5).astype(np.float32),(Y*s*3.2*2**i%38+.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); a*=.55
        return t
    ss=3; Y,X=np.mgrid[:64*ss,:256*ss]/ss; oy=32; d=np.stack([(X-128)/F/1.04,(oy+YH-Y)/F/1.04,np.ones_like(X,float)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); base=sky(d); s=np.clip((d*sund).sum(-1),-1,1)
    n=noise(X,Y,.014,4)+(1.75-Y/19.)*(.55+.45*np.clip(np.abs(X-145)/70,0,1)); cov=np.clip(n*.75,0,1)**1.1*np.clip((56-Y)/14,0,1); veil=np.clip((13-Y)/8,0,1); cov=np.maximum(cov,veil); edge=np.clip(1-np.abs(n*.75-.32)*2.2,0,1); lit=np.array([1.3,.42,.12])*(.25+1.6*np.exp((s-1)*9))[...,None]*edge[...,None]; cl=np.array([.050,.035,.085])+lit*(1-veil[...,None])
    im=tone(base*(1-cov[...,None]*.86)+cl*cov[...,None]*.9)*255; im=im.reshape(64,ss,256,ss,3).mean((1,3)); im[:6]=im[0].mean(0)
    # one palette per vertical strip of 32 (7 for 8: the two darkest edges share)
    strips=[im[:,x*32:x*32+32] for x in range(8)]; use=[1,2,3,4,5,6,7,1]; pals={}; obj=np.zeros((128,128),int); vis=np.zeros_like(im)
    for p in range(1,8):
        px=np.concatenate([strips[i].reshape(-1,3) for i in range(8) if use[i]==p]); pals[p]=kmeans(px,15)
    for i in range(8):
        pal_=pals[use[i]]; e=np.zeros((66,34,3)); out=np.zeros((64,32),int)
        for y in range(64):
            for x in range(32):
                c=strips[i][y,x]+e[y,x+1]; k=int(((pal_-c)**2).sum(1).argmin()); out[y,x]=k+1; r=np.clip(c-pal_[k],-24,24)*.9; e[y,x+2]+=r*7/16; e[y+1,x]+=r*3/16; e[y+1,x+1]+=r*5/16; e[y+1,x+2]+=r/16
        vis[:,i*32:i*32+32]=pal_[out-1]
        for r in range(2): n_=i+r*8; obj[(n_//4)*32:(n_//4)*32+32,(n_%4)*32:(n_%4)*32+32]=out[r*32:r*32+32]
    open(OUT+"sea_obj.bin","wb").write(b"".join(planar(obj[y:y+8,x:x+8],4) for y in range(0,128,8) for x in range(0,128,8)))
    P=np.zeros(256,int); P[1:128]=to15(pal)[:127]
    P[129]=0x7fff; P[130]=0x5ef7
    for p in range(1,8): P[128+p*16+1:128+p*16+16]=to15(pals[p])[:15] if len(pals[p])==15 else np.r_[to15(pals[p]),np.zeros(15-len(pals[p]),int)]
    top=int(to15(im[0].mean(0))); hz=int(to15(pal[np.argsort(-pal.sum(1))[25]]*0+tone(sky(np.array([[.45,.012,.9]])))[0]*255)); P[0]=top; open(OUT+'sea_hz.bin','wb').write(bytes([64,0,0,top&255,top>>8,1,0,0,hz&255,hz>>8,0])); open(OUT+"sea_pal.bin","wb").write(words(P))
    m=np.full((128,128),240)
    for y in range(128):
        for x in range(128):
            if y>=40: m[y,x]=min(max(x-40,0),14)*16+min(y-40,15)
    open(OUT+"sea_m.bin","wb").write(m.astype(np.uint8).tobytes())
    cv2.imwrite("/tmp/sky.png",cv2.resize(vis.astype(np.uint8),None,fx=4,fy=4,interpolation=0)[...,::-1])
