# chrome balls. every pixel of a ball knows where its mirrored ray lands on the floor, relative to the ball: u + v. a floor square is dark or light by parity(floor(u+U) + floor(v+V)),
# so two bitmaps (one for U, one for V, by sub-square phase) and one XOR give the reflection, 8 pixels and 2 bit planes at a time
from trace import *; from lib import *; import cv2
NH=12; FOGC=rgb("ffdca4"); LI,DK=rgb("fbf0e4"),rgb("231a46")
SKY=[(0,"ffe9b0"),(.06,"ffc07a"),(.16,"f4807a"),(.32,"9a5aa8"),(.6,"3c3f94"),(1,"161f58")]
THEMES=[(rgb("ffdca4"),rgb("fbf0e4"),rgb("231a46"),SKY),
 (rgb("e4f6ff"),rgb("ffffff"),rgb("c81e34"),[(0,"f2fbff"),(.06,"cdeeff"),(.16,"8fd2fb"),(.32,"4f9eee"),(.6,"2560cf"),(1,"113a9e")]),
 (rgb("ff5fc0"),rgb("5ff0f6"),rgb("180c40"),[(0,"ffb0dc"),(.06,"ff66c4"),(.16,"b43ce0"),(.32,"5a2ccc"),(.6,"261a86"),(1,"0a0838")])]
def theme(i): global FOGC,LI,DK,SKY; FOGC,LI,DK,SKY=THEMES[i]
def ramp(t):
    t=float(t)
    for (a,c),(b,d) in zip(SKY,SKY[1:]):
        if t<=b: f=(t-a)/(b-a); return rgb(c)*(1-f)+rgb(d)*f
    return rgb(SKY[-1][1])
fogk=lambda z:1-np.exp(-np.maximum(0,z-1.5)/9.)
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.; LEV=np.array([0,.07,.16,.3,.5,.85])
SH=[dict(n="hero",x=0.,z=3.3,R=.94,H=[1.10],s=128)]+[dict(n=n,x=x,z=z,R=R,H=list(R+.004+(np.arange(NH)/(NH-1))**1.35*top),s=64) for n,x,z,R,top in(("front",-1.05,3.7,.525,1.45),("right",1.2,4.6,.66,1.5),("back",0.,5.8,.82,1.45))]+[dict(n="glass",x=0.,z=3.3,R=.94,H=[1.10],s=128,kind="glass")]
def geom(b,cy,key={}):          # corner of the sprite: centred on what the ball really covers (off-axis spheres are ellipses)
    k=(b["n"],cy)
    if k not in key:
        sx=128+F*b["x"]/b["z"]; sy=HZ+F*(HC-cy)/b["z"]; s=b["s"]; x0,y0=int(sx-s),int(sy-s); h=ball(b["x"],cy,b["z"],b["R"],x0,y0,2*s,2*s)[0]; r=np.where(h.any(1))[0]; c=np.where(h.any(0))[0]
        assert max(r[-1]-r[0],c[-1]-c[0])<s,(b["n"],r[-1]-r[0]+1,c[-1]-c[0]+1); key[k]=(int(round(x0+(c[0]+c[-1]+1-s)/2)),int(round(y0+(r[0]+r[-1]+1-s)/2)))
    return key[k]
def static(b):          # class (planes 2,3), and planes 0,1 of everything that is not floor
    cy=b["H"][len(b["H"])//3]; x0,y0=geom(b,cy); s=b["s"]; hit,fl,u,v,D,r,n,sh=ball(b["x"],cy,b["z"],b["R"],x0,y0,s,s,b.get("kind","chrome")); j,i=np.mgrid[:s,:s]; d=B4[j%4,i%4]
    k=fogk(np.where(fl,D+b["z"]*.6,0)); far=k+(d-.5)*.30; ft=lambda a:np.abs(np.gradient(a)[0])+np.abs(np.gradient(a)[1]); foot=np.where(fl,np.maximum(ft(np.where(fl,u,0)),ft(np.where(fl,v,0))),0)+(d-.5)*.25; e=np.clip(r[...,1],0,1)*1.6; q=np.clip(np.floor(np.interp(e,LEV,np.arange(6))+d),0,5).astype(int); q=np.where((r@SUN)>.965,6,q)+1
    idx=np.where(fl,np.where((far>.88)|(foot>.75),1,np.where(foot>.48,99,np.where(far>.50,12,8))),q); floor=(idx>=8)&(idx<99); idx=np.where(idx==99,15,idx); return hit,floor&hit,np.where(hit,idx,0)
def tables(b,cy,hit,floor,idx):   # -> U planes [32 phases], V planes [16]
    x0,y0=geom(b,cy); s=b["s"]; h2,fl,u,v,D,r,n,sh=ball(b["x"],cy,b["z"],b["R"],x0,y0,s,s,b.get("kind","chrome")); m=hit&floor; good=m&fl&h2
    g=lambda a:np.minimum(.45,(np.abs(np.gradient(a)[0])+np.abs(np.gradient(a)[1]))*.5); gu,gv=g(np.where(fl,u,0)),g(np.where(fl,v,0)); fr=lambda a:np.abs(a-np.round(a)); lit=good&~sh; U=[];V=[]
    for p in range(32): a=u+p/16.; U.append(np.where(lit,(np.floor(a).astype(int)&1)|(fr(a)<gu)*2,np.where(m,np.where(good,0,1),idx&3)))
    for p in range(16): a=v+p/16.; V.append(np.where(lit,(np.floor(a).astype(int)&1)|(fr(a)<gv)*2,0))
    return U,V
def pack(im):           # 64 x 64 of 2-bit pixels -> 512 words: 8 tile rows x 8 tiles x 8 lines, plane 0 low, plane 1 high
    t=im.reshape(8,8,8,8).transpose(0,2,1,3); w=128>>np.arange(8); return ((((t&1)*w).sum(-1))|(((t>>1&1)*w).sum(-1))<<8).reshape(-1).astype('<u2')
def dest(c,k): tr,tc,r=k//64,k//8%8,k%8; col=tc+8*(c%2); return (c//2)*1024+((col&1)*8+r)*64+tr*8+col//2
def cells(b): return [(0,0),(64,0),(0,64),(64,64)] if b["s"]==128 else [(0,0)]
if __name__=="__main__":
    ub=[];vb=[];st=[];used=[]; info=[]
    for b in SH:
        hit,floor,idx=static(b); C=cells(b); T=[tables(b,h,hit,floor,idx) for h in b["H"]]; info.append((len(ub),len(vb)))
        for (cx,cy_) in C:
            sl=(slice(cy_,cy_+64),slice(cx,cx+64)); un=np.zeros(512,int)
            for U,V in T: a=np.stack([pack(q[sl]) for q in U]); c=np.stack([pack(q[sl]) for q in V]); ub.append(a.tobytes()); vb.append(c.tobytes()); un|=(np.bitwise_or.reduce(a,0)!=np.bitwise_and.reduce(a,0))|np.bitwise_or.reduce(c,0)
            used.append(un>0); st.append(np.where(hit[sl],idx[sl],0))
    print("U banks",len(ub),"V half banks",len(vb),"words per cell",[int(u.sum()) for u in used],"first",info)
    open(OUT+"ball_u.bin","wb").write(b"".join(ub)); vb+=[b"\0"*16384]*(len(vb)&1); open(OUT+"ball_v.bin","wb").write(b"".join(vb))
    # start picture of the sprite page (planes 2,3 never change): hero page, and three-ball page
    def page(cs): a=np.zeros((128,128),int); [a.__setitem__((slice(y,y+64),slice(x,x+64)),c) for c,(x,y) in zip(cs,[(0,0),(64,0),(0,64),(64,64)])]; return b"".join(planar(a[y:y+8,x:x+8],4) for y in range(0,128,8) for x in range(0,128,8))
    open(OUT+"page0.bin","wb").write(page(st[:4])); open(OUT+"page1.bin","wb").write(page(st[4:7])); open(OUT+"page2.bin","wb").write(page(st[7:]))
    def planes01(cs):      # the same page, planes 0 and 1 only, in upload order: what never changes is put there once
        o=np.zeros(2048,'<u2')
        for c,im in enumerate(cs): 
            w=pack(im&3)
            for k in range(512): o[dest(c,k)]=w[k]
        return o.tobytes()
    open(OUT+"pb0.bin","wb").write(planes01(st[:4])); open(OUT+"pb1.bin","wb").write(planes01(st[4:7])); open(OUT+"pb2.bin","wb").write(planes01(st[7:]))
    # code: one block per 8 pixels that can change
    o=[]; SHOT=[[0,1,2,3],[4,5,6],[7,8,9,10]]
    for sh_,cs in enumerate(SHOT):
        for c,q in enumerate(cs):
            o.append(f"Xor{sh_}_{c}:"); pg=-1; n=0
            for k in np.where(used[q])[0]:
                k=int(k)
                if k//128!=pg: pg=k//128; o+=[f" lda.w #!SCR+{pg*256}"," tcd"]
                o+=[f" lda.w ${k*2:04x},y",f" eor.b ${(k%128)*2:02x}",f" sta.w !PB+{dest(c,k)*2}"]; n+=1
            o+=[" lda.w #$0000"," tcd"," rtl"]; print("shot",sh_,"cell",c,n,"blocks")
    open(OUT+"xor.asm","w").write("\n".join(o)+"\n")
    # palettes: 7 skies, 4 near floor, 4 far floor
    def pal(t):
        t=np.array(t); L=[ramp(v) for v in LEV]+[rgb("fffbe8")]
        for k in(.16,.66):
            li,dk=LI*(1-k)+FOGC*k,DK*(1-k)+FOGC*k; L+=[dk,li,dk*.66+li*.34,dk*.34+li*.66]
        return [np.clip(c*t,0,255) for c in L]
    for th,tints in enumerate([[(.97,.98,1.)]*3,[(1.,1.,1.),(1.,.80,.36),(.62,.95,.72)],[(.92,1.,1.)]*3]):
        theme(th); cg=np.zeros(256,int); cg[129:132]=to15(np.array(FONTPAL)); P=[pal(t) for t in tints]
        for k,p in enumerate(P):
            for q in(1,4): cg[128+16*(k+q)+1:128+16*(k+q)+16]=to15(np.array(p))
        cg[1]=int(to15(LI)); cg[2]=int(to15(DK)); open(OUT+f"ball_pal{th}.bin","wb").write(words(cg))
    # floor: 2 solid characters, 4 x 4 of them per square; scales and colours line by line
    m7=bytearray()
    for y in range(128):
        for x in range(128): m7.append(1+(((x>>2)+(y>>2))&1))
    ch=np.zeros((256,64),np.uint8); ch[1]=2; ch[2]=1; open(OUT+"floor_map.bin","wb").write(m7); open(OUT+"floor_chr.bin","wb").write(ch[:4].tobytes())
    N=40; A=[];Dd=[]
    for y in range(224):
        if y<HZ: A.append(256); Dd.append(0); continue
        dy=y+.5-HZ; A.append(min(32767,round(32*HC/dy*256))); dep=32*F*HC/dy; dep=(dep+512)%1024-512; Dd.append(round(dep/(y+1+N)*256))
    def tab16(L): o=bytearray(); [o.extend(bytes([0x80|112])+words(L[a:a+112])) for a in(0,112)]; return bytes(o)+b"\0"
    open(OUT+"m7a.bin","wb").write(tab16(np.array(A)&0xffff)); open(OUT+"m7d.bin","wb").write(tab16(np.array(Dd)&0xffff))
    def cgl(L): return b"".join(bytes([1,i,i])+words([v]) for i,v in L)+b"\0"
    for th in range(3):
      theme(th); e=np.zeros(3); c1=[];c2=[]
      def dith(c):
          global e
          t=c*31/255+e*.9; q=np.clip(np.round(t),0,31); e=np.clip(t-q,-.5,.5); return int(q[0])|int(q[1])<<5|int(q[2])<<10
      for y in range(224):
          if y<HZ: el=(HZ-y-.5)/F; c1.append((0,dith(ramp(el/math.sqrt(1+el*el)*1.6)))); c2.append((2,int(to15(FOGC))))
          else: k=float(fogk(F*HC/(y+.5-HZ))); c1.append((1,int(to15(LI*(1-k)+FOGC*k)))); c2.append((0,0) if y==HZ else (2,int(to15(DK*(1-k)+FOGC*k))))
      open(OUT+f"ball_c1{th}.bin","wb").write(cgl(c1)); open(OUT+f"ball_c2{th}.bin","wb").write(cgl(c2))
    open(OUT+"ball_tm.bin","wb").write(bytes([34,0x00,0x00, int(HZ)-34,0x10,0x00, 1,0x11,0x01, 0]))
    # where the sprites go by height; the shadow of each ball: line range and half width
    d=[f"!NH = {NH}",f"!M7N = {N}",f"!HZ = {int(HZ)}"]; t=[]
    wl=lambda n,a:t.append(f"{n}: dw "+",".join(str(int(v)&0xffff) for v in a)); bl=lambda n,a:t.append(f"{n}: db "+",".join(str(int(v)&255) for v in a))
    fine=64
    for k,b in enumerate(SH):
        lo,hi=b["H"][0],b["H"][-1]; hs=[lo+(hi-lo)*i/(fine-1) for i in range(fine)]; sx=128+F*b["x"]/b["z"]
        bl(f"by{k}",[geom(b,h)[1] for h in hs]); wl(f"gy{k}",[round(HZ+F*(HC+h)/b["z"]-b["s"]/2) for h in hs]); bl(f"bh{k}",[int(np.abs(np.array(b["H"])-h).argmin()) for h in hs]); d+= [f"!BX{k} = {geom(b,b['H'][len(b['H'])//2])[0]}",f"!BPU{k} = {round(((b['x']%2)*16))&31}",f"!BPV{k} = {round(((b['z']%2)*16))&31}",f"!BU{k} = {info[k][0]}",f"!BV{k} = {info[k][1]}",f"!PAR{k} = {round(F/b['z']/16*256)}"]
        sz=SUN[1]; ys=[];ws=[]        # the sun is straight ahead and high: a shadow slides only sideways... its depth offset is kept small
        for y in range(int(HZ)+1,224):
            z=F*HC/(y+.5-HZ); q=1-((z-b["z"])/(b["R"]*1.02))**2
            if q>0: ys.append(y); ws.append(round(b["R"]*1.02*math.sqrt(q)*F/z))
        m=.42/.90; per=lambda h:m*h/HC*256; rng=(b["H"][-1]-b["H"][0])/63.; y0=ys[0]+.5-HZ
        d+=[f"!SDX{k} = {round(per(b['H'][0])*(y0-1))}",f"!SDS{k} = {round(per(b['H'][0]))}",f"!SHX{k} = {round(per(rng)*(y0-1)/4)}",f"!SHS{k} = {round(per(rng))}"]
        d+=[f"!SY{k} = {ys[0]}",f"!SN{k} = {len(ys)}"]; bl(f"sw{k}",ws); bl(f"sx{k}",[round(F*b["x"]*(y+.5-HZ)/(F*HC)+128) if abs(b["x"])<9 else 128 for y in ys])
    for k,b in enumerate(SH):     # where the sun sits on each ball
        h,fl,idx=static(b); yx=np.argwhere(idx==7); y_,x_=(yx.mean(0) if len(yx) else np.array([b["s"]*.2,b["s"]*.35])); d+=[f"!GX{k} = {round(x_)-7}",f"!GY{k} = {round(y_)-7}"]
    wl("surge",[round(40+44*math.exp(-i/6.)) for i in range(24)]); bl("bounce",[round(63*4*(i/48)*(1-i/48)) for i in range(48)]); bl("cos256",[round(127*math.cos(i*math.pi/128)) for i in range(448)])
    # second sprite table: font on top, small mirror balls for the balls inside the balls
    ob=np.zeros((128,128),int); f=font(); ob[32:64]=np.where(f==1,1,np.where(f==2,2,np.where(f==3,3,0))); MS=[]
    yy,xx=np.mgrid[:16,:16]
    for m,(rx,ry) in enumerate([(7.4,7.4),(5.6,7.),(5.6,5.6),(4.2,5.4),(4.,4.),(2.9,3.8),(2.6,2.6),(1.9,2.4)]):
        X,Y=(xx-7.5)/rx,(yy-7.5)/ry; q=X*X+Y*Y; im=np.where(q<1,np.select([Y<-.35,Y<-.12,Y<.12,Y<.3],[6,5,3,1],np.where(Y<.55,11,10)),0); im=np.where((q<1)&((X+.35)**2+(Y+.5)**2<.07),7,im); ob[64:80,m*16:m*16+16]=im; MS.append(rx)
    for m,L in enumerate((3,6,8)):
        X,Y=xx-7.5,yy-7.5; q=(np.abs(X)*np.abs(Y)*6+np.abs(X)+np.abs(Y))<L; ob[80:96,m*16:m*16+16]=np.where(q,1,0)
    mt=[]; eye=np.array([0,HC,0.]); bs=SH[1:4]; pairs=[(0,1),(0,2),(1,0),(1,2),(2,0),(2,1)]
    for bi,oi in pairs:
        A_,B_=bs[bi],bs[oi]
        for hb in range(8):
            for ho in range(16):
                ca=np.array([A_["x"],A_["H"][0]+(A_["H"][-1]-A_["H"][0])*(hb+.5)/8,A_["z"]]); co=np.array([B_["x"],B_["H"][0]+(B_["H"][-1]-B_["H"][0])*(ho+.5)/16,B_["z"]]); p=ca.copy()
                for _ in range(8): e=eye-p; e/=np.linalg.norm(e); w=co-p; w/=np.linalg.norm(w); n_=e+w; n_/=np.linalg.norm(n_); p=ca+A_["R"]*n_
                fac=float(n_@((eye-p)/np.linalg.norm(eye-p))); D=np.linalg.norm(co-p); r=F*A_["R"]/A_["z"]*.5*B_["R"]/(D+.5*A_["R"]); sq=0 if fac>.55 else 1; x0,y0=geom(A_,ca[1]); px,py=128+F*p[0]/p[2]-x0,HZ+F*(HC-p[1])/p[2]-y0
                k=int(np.argmin([abs(r-MS[2*i]) for i in range(4)]))*2+sq; mt+=[round(px)-8,round(py)-8,0x80+2*k if fac>.2 else 0,0]
    bl("mini",mt)
    open(OUT+"ball_obj.bin","wb").write(b"".join(planar(ob[y:y+8,x:x+8],4) for y in range(0,128,8) for x in range(0,128,8)))
    open(OUT+"balls_def.inc","w").write("\n".join(d)+"\n"); open(OUT+"balls_dat.inc","w").write("\n".join(t)+"\n"); print("\n".join(x for x in d if "SY" in x or "SN" in x))
