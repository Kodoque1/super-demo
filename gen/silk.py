# silk on a moving ball: a 16-number neural simulation (see cloth/), turned into console code. nothing here is a recording: the console runs the network, unfolds 13x13 points, and draws them
from lib import *; import os
z=np.load("silk_net.npz"); K=int(z["K"]); m,V,sg,r=z["m"],z["V"],z["sg"],z["r"]; Hd=z["a"].shape[1]
W_,H_,CX,CY=128,92,64,51; SR=21.; TV=1.5; BACK=9; ROWS=4; FX=0x800; TA,TB=0xf0,0xf1; q6=lambda w:np.clip(np.round(w*64),-63,63).astype(int)
wa,wc=q6(z["a"]),q6(z["c"]); ba=np.round(z["b"]*2048).astype(int); bc=np.round(z["d"]*2048).astype(int); rs=[1 if q>.09 else 2 for q in r]           # r = 1/8 or 1/16
B=V*sg[None]; B=B.reshape(13,13,3,K); M=m.reshape(13,13,3).copy(); UX,UY,UV=8.,4.,65536/(2*TV*14)/32/4
bx,by,bv=np.round(B[:,:,0]*UX).astype(int),np.round(B[:,:,1]*UY).astype(int),np.round(B[:,:,2]*UV).astype(int); print("largest",abs(bx).max(),abs(by).max(),abs(bv).max())
for b in(bx,by): b[abs(b)<2]=0
bv[abs(bv)<2]=0; mx=np.round((M[...,0]+CX)*256).astype(int); my=np.round((M[...,1]+CY-1.5)*128).astype(int); mv=np.round((M[...,2]/14/TV*.5+.5)*65536).astype(int)
print("products per picture: network",36*Hd+Hd*K,"unfolding",(bx!=0).sum()+(by!=0).sum()+(bv!=0).sum())
# ---- the console's own arithmetic, here first
i16=lambda v:((v+32768)&65535)-32768
class Sim:
    def __init__(s,z0,z1): s.z,s.p=np.round(z1*8192).astype(int),np.round(z0*8192).astype(int)
    def step(s,u):
        cz=s.z>>8; d=s.z-s.p; cv=np.array([np.clip(d[k]>>(5 if rs[k]==1 else 4),-128,127) for k in range(K)]); i=np.r_[cz,cv,np.clip(u,-128,127)]; pre=i@wa+ba; s.over=np.abs(pre).max(); h=np.clip(pre>>6,0,127); o=h@wc+bc; n=s.z+d-(d>>3)+np.array([o[k]>>rs[k] for k in range(K)]); s.p,s.z=s.z,np.clip(n,-32000,32000)
    def grid(s): c=s.z>>8; return np.stack([mx+bx@c,my+by@c,np.clip(mv+4*(bv@c),0,65535)],-1)
def fine(g): f=np.zeros((25,25,3),int); f[::2,::2]=g; f[::2,1::2]=(f[::2,:-1:2]+f[::2,2::2])>>1; f[1::2]=(f[:-1:2]+f[2::2])>>1; return f
def tone(c): return (1-np.exp(-np.asarray(c)*1.4))**(1/1.8)
u_=np.linspace(-TV,TV,128)*1.0; f_=np.clip(np.where(u_>.99,.99-(u_-.99)*.6,u_),0,1); b_=np.clip(-u_,0,1.2)
RAMPC=tone(np.outer(f_**1.6,[.66,.012,.055])*1.6+np.outer(f_**14,[1.0,.30,.30])*.62+np.outer(f_**60,[1,.85,.8])*.85+np.array([.045,.0,.018])+np.outer(b_**1.2,[.22,.0,.045])*.8)*255
def ball():
    Y,X=np.mgrid[:H_,:W_]; x,y=(X-CX+.5)/(SR*.985),-(Y-CY+.5)/(SR*.985); rr=x*x+y*y; zz=np.sqrt(np.clip(1-rr,0,1)); n=np.stack([x,y,zz],-1); d=np.clip(n@np.array([-.42,.5,.757]),0,1)[...,None]; ry=2*zz*y; env=np.clip(ry*1.2+.15,0,1)[...,None]
    c=np.array([1.0,.60,.16])*(d**1.2*.55+.05)+np.array([1.,.78,.42])*env**3*.7+np.array([1,1,.9])*d**40*1.6+np.array([.35,.12,.03])*np.clip(-ry,0,1)[...,None]*.9; return tone(c)*255,rr<1
BC,BM=ball()
def draw(f,ro=ROWS):
    im=np.zeros((H_*W_*2),int); 
    def st(r,c,wide):
        a=(f[r,c,1]&0xff80)+(f[r,c,0]>>8); n=1 if not wide else 2; i0=f[r,c,2]>>9; i1=((f[r,c,2]+f[r,c+n,2])>>1)>>9; i1=min(i1,127)
        for y in range(ro if not wide else ro+1):
            for x in range(2*n): im[(a+y*W_+x)%len(im)]=i0+1
            for x in range(2*n,6 if not wide else 8): im[(a+y*W_+x)%len(im)]=i1+1
    for r in range(BACK):
        for c in range(0,24,2): st(r,c,1)
    k=im[:H_*W_].reshape(H_,W_); k[BM]=1000+np.arange(BM.sum())
    for r in range(BACK,25):
        for c in range(24): st(r,c,0)
    return im[:H_*W_].reshape(H_,W_)
if __name__=="__main__":
    # ---- colours
    pr=nearest(RAMPC,kmeans(RAMPC,110)); pal_r=kmeans(RAMPC,110); pb=kmeans(BC[BM],90); slot=[i for i in range(1,256) if not 128<=i<=131]; sr=slot[:len(pal_r)]; sb=slot[len(pal_r):len(pal_r)+len(pb)]
    e=np.zeros(3); r1=nearest(RAMPC,pal_r); r2=nearest(np.clip(2*RAMPC-pal_r[r1],0,255),pal_r); ramp=np.array(sr)[r1]|np.array(sr)[r2]<<8; open(OUT+"silk_c.bin","wb").write(words(ramp))
    E=np.zeros((H_+1,W_+2,3)); bi=np.zeros((H_,W_),int)
    for y in range(H_):
        for x in range(W_):
            if BM[y,x]: c=BC[y,x]+E[y,x+1]; k=int(((pb-c)**2).sum(1).argmin()); bi[y,x]=sb[k]; q=np.clip(c-pb[k],-20,20)*.9; E[y,x+2]+=q*7/16; E[y+1,x]+=q*3/16; E[y+1,x+1]+=q*5/16; E[y+1,x+2]+=q/16
    P=np.zeros(256,int); P[sr]=to15(pal_r); P[sb]=to15(pb); P[129]=0x7fff; P[130]=0x5ef7; open(OUT+"silk_pal.bin","wb").write(words(P))
    from statue_hue import hue15; g=[(lambda c:int(c[0]|c[1]<<5|c[2]<<10))(hue15(np.array([25.5,24.5,24.])*(1-v)**1.1+np.array([9.5,9.,10.])*v)) for v in np.linspace(0,1,40)]; open(OUT+"silk_g.bin","wb").write(b"".join(bytes([4,0,0,int(c)&255,int(c)>>8]) for c in g)+b"\0")
    T1=np.array([[(c-128)*b for b in range(64)] for c in range(256)]); open(OUT+"silk_t1.bin","wb").write(words(T1&65535)); open(OUT+"silk_t4.bin","wb").write(words((T1*4)&65535))
    open(OUT+"silk_z.bin","wb").write(words(np.round(z["z0"]*8192).astype(int)&65535)+words(np.round(z["z1"]*8192).astype(int)&65535))
    mp=np.full((128,128),240); mp[40:56,40:52]=np.arange(12)[None]*16+np.arange(16)[:,None]; open(OUT+"silk_m.bin","wb").write(mp.astype(np.uint8).tobytes())
    # ---- code. dp: $80 inputs as table rows (36 words), $c8 hidden (24 words); table rows are 128 bytes
    def term(b,dp,t): return f" ldx.b ${dp:02x}\n {'adc' if b>0 else 'sbc'}.l ${t:02x}8000+{abs(b)*2},x\n"
    def terms(bs,dps,t):
        o=""
        for b,d in sorted(zip(bs,dps),key=lambda q:q[0]<0):
            b=int(b)
            while b: k=max(-63,min(63,b)); o+=term(k,d,t); b-=k
        return o
    with open(OUT+"silk_net.asm","w") as f:
        f.write("SilkNet:\n")
        for h in range(Hd): f.write(f" lda.w #{int(ba[h])&65535}\n clc\n"+terms(wa[:,h],[0x80+2*i for i in range(2*K+4)],TA)+f" cmp.w #$8000\n bcs .z{h}\n asl\n cmp.w #$4000\n bcs .m{h}\n and.w #$ff80\n ora.w #$4000\n bra .s{h}\n.m{h} lda.w #$7f80\n bra .s{h}\n.z{h} lda.w #$4000\n.s{h} sta.b ${0xc8+2*h:02x}\n")
        for k in range(K): f.write(f" lda.w #{int(bc[k])&65535}\n clc\n"+terms(wc[:,k],[0xc8+2*h for h in range(Hd)],TA)+f" sta.w !so+{2*k}\n")
        f.write(" rtl\n")
    cost=0; parts=[[],[]]
    for j in range(13):
        for i in range(13):
            a=FX+(j*2*25+i*2)*6; s=""
            for q,(mm,bb,t) in enumerate(((mx,bx,TA),(my,by,TA),(mv,bv,TB))): s+=f" lda.w #{int(mm[j,i])&65535}\n clc\n"+terms(bb[j,i],[0x80+2*k for k in range(K)],t)+f" sta.w ${a+q*2:04x}\n"
            parts[0 if j<7 else 1].append(s)
    for p in(0,1): open(OUT+f"silk_d{p}.asm","w").write(f"SilkD{p}:\n"+"".join(parts[p])+" rtl\n")
    with open(OUT+"silk_s.asm","w") as f:
        f.write("SilkS:\n clc\n"); ad=lambda r,c,q:FX+(r*25+c)*6+q*2; mid=lambda a,b,o:f" lda.w ${a:04x}\n adc.w ${b:04x}\n ror\n sta.w ${o:04x}\n"
        for r in range(0,25,2):
            for c in range(1,25,2):
                for q in range(3): f.write(mid(ad(r,c-1,q),ad(r,c+1,q),ad(r,c,q)))
        for r in range(1,25,2):
            for c in range(25):
                for q in range(3): f.write(mid(ad(r-1,c,q),ad(r+1,c,q),ad(r,c,q)))
        f.write(" rtl\n")
    for bf in(0,1):
        base=0x7f0000+bf*0x4000
        with open(OUT+f"silk_r{bf}.asm","w") as f:
            f.write(f"SilkR{bf}:\n")
            def stamp(n,rows,w):
                s=f" lda.w ${FX+4:04x},y\n adc.w ${FX+4+n*6:04x},y\n ror\n xba\n and.w #$00fe\n tax\n lda.l SilkC|$800000,x\n sta.b $70\n lda.w ${FX+4:04x},y\n xba\n and.w #$00fe\n tax\n lda.l SilkC|$800000,x\n sta.b $72\n lda.w ${FX+2:04x},y\n and.w #$ff80\n sta.b $74\n lda.w ${FX:04x},y\n xba\n and.w #$00ff\n ora.b $74\n tax\n lda.b $72\n"
                for x in range(0,2*n,2): s+="".join(f" sta.l ${base+y*W_+x:06x},x\n" for y in range(rows))
                s+=" lda.b $70\n"
                for x in range(2*n,w,2): s+="".join(f" sta.l ${base+y*W_+x:06x},x\n" for y in range(rows))
                return s+f" tya\n clc\n adc.w #{6*n}\n tay\n"
            f.write(" ldy.w #0\n.r0\n lda.w #12\n sta.b $76\n.c0\n"+stamp(2,ROWS+1,8)+f" dec.b $76\n beq +\n jmp .c0\n+ iny\n iny\n iny\n iny\n iny\n iny\n cpy.w #{BACK*150}\n bcs +\n jmp .r0\n+\n")
            for y in range(H_):
                xs=np.where(BM[y])[0]
                if len(xs)==0: continue
                a,b=xs[0],xs[-1]+1
                for x in range(a,b-1,2): f.write(f" lda.w #{bi[y,x]|bi[y,x+1]<<8}\n sta.l ${base+y*W_+x:06x}\n")
                if (b-a)&1: f.write(f" lda.w #{bi[y,b-2]|bi[y,b-1]<<8}\n sta.l ${base+y*W_+b-2:06x}\n")
            f.write(f" ldy.w #{BACK*150}\n.r1\n lda.w #24\n sta.b $76\n.c1\n"+stamp(1,ROWS,6)+f" dec.b $76\n beq +\n jmp .c1\n+ iny\n iny\n iny\n iny\n iny\n iny\n cpy.w #{25*150}\n bcs +\n jmp .r1\n+ rtl\n")
    open(OUT+"silk_dat.inc","w").write("SilkSh: dw "+",".join(map(str,rs))+"\n")
    # ---- a rehearsal with the console's arithmetic
    s=Sim(z["z0"],z["z1"]); o=[]; bpx=bpy=vx=vy=0.; tx=ty=0; pu=np.zeros(2); ov=0
    for t in range(110):
        if t>=24 and t%9==6: k=(t-24)//9; tx=[1.1,-1.1,.9,-1.,1.1,-.6,0,.8,-.9][k%9]; ty=[0,.5,-.3,.4,.6,-.5,0,.4,0][k%9]
        for _ in range(4): vx+=((tx-bpx)*11-vx*5)/60; vy+=((ty-bpy)*11-vy*5)/60; bpx+=vx/60; bpy+=vy/60
        nu=np.array([vx/3,vy/1.7])*32; s.step(np.r_[pu,nu].round().astype(int)); pu=nu; ov=max(ov,s.over)
        if t in(1,9,15,22,34,38,45,54,62,75,90,105):
            im=draw(fine(s.grid())); q=np.zeros((H_,W_,3))+90; k=(im>0)&(im<1000); q[k]=RAMPC[im[k]-1]; k=im>=1000; q[k]=BC[BM][im[k]-1000]; o.append(cv2.resize(q.astype(np.uint8),None,fx=3,fy=3,interpolation=0))
    print("largest sum",ov,"of 32767"); cv2.imwrite("/tmp/cl.png",np.vstack([np.hstack(o[i:i+4]) for i in(0,4,8)])[...,::-1])
