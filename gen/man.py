# the man: tables and code for his physics (man_sim.c, man_code.py), the controller learned for it, the lit profiles his limbs are painted with, balls, floor
from lib import *
import ctypes,subprocess,man_code as MC
SRC="man_sim.c"; subprocess.run(["gcc","-O2","-shared","-fPIC","-Wl,-Bsymbolic",SRC,"-o",OUT+"man_sim.so","-lm"],check=True); LB=ctypes.CDLL(OUT+"man_sim.so"); LB.init(); P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
g=lambda n,s,t=ctypes.c_int16:np.ctypeslib.as_array((t*int(np.prod(s))).in_dll(LB,n)).reshape(s).astype(int)
STEPS=144; ROW=212; NB,DB=MC.NB,MC.DB
R=np.load("man_ref.npz")['R'].astype(np.float32).copy(); q_=np.load("man_pol.npz"); KI=q_['K'].astype(np.int32); TG=q_['G'].astype(np.int16); THROWS=q_['throws'].astype(np.int32).reshape(-1,6)      # step, dx from the neck, height, speeds, kind
def play(steps=STEPS): o=np.zeros((steps*2,40),np.int16); t=THROWS.copy(); return LB.film(P(R),len(R),P(KI),P(TG),steps,P(t),len(t),P(o),0,None),o
w2=lambda a:words(np.asarray(a).astype(np.int64)&65535)
SC,ZM=.844,1.7; W_,H_=128,100; CX,FY=64,93
Hp,Ch,Nk,Ht,SL,EL,HL,SR_,ER,HR,PL,KL,FL,TL,PR,KR,FR,TR,HM,HB=range(20)
# part: from, to, radii in canvas dots, material (0 skin 1 shirt 2 shorts 3 shoe 4 hair), length
PARTS=[(PL,KL,4.6,3.6,2,16),(KL,FL,3.4,2.2,0,16),(FL,TL,2.5,2.1,3,7.6),(PR,KR,4.6,3.6,2,16),(KR,FR,3.4,2.2,0,16),(FR,TR,2.5,2.1,3,7.6),(SL,EL,3.0,2.4,1,11),(EL,HL,2.3,1.8,0,10.2),(SR_,ER,3.0,2.4,1,11),(ER,HR,2.3,1.8,0,10.2),(Hp,Ch,5.0,6.0,1,15),(SL,SR_,3.1,3.1,1,11.2),(PL,PR,4.4,4.4,2,5.8),(Nk,Ht,3.0,4.1,0,7.6),(HM,HB,4.0,3.9,4,3)]; BIAS={11:-3,13:2,14:2}
LV=np.array([-.52,.60,.61]); LV/=np.linalg.norm(LV); RV=np.array([.85,.25,-.46]); RV/=np.linalg.norm(RV)
MAT=[((.86,.50,.33),(.35,.55,.8)),((.95,.62,.05),(.5,.6,.9)),((.07,.16,.42),(.3,.5,.9)),((.85,.85,.88),(.4,.5,.7)),((.16,.07,.045),(.5,.45,.5))]
def tone(c): return (1-np.exp(-np.asarray(c)*1.55))**(1/1.8)
def shade(n,mat):      # n: (...,3) view-space normals
    a,r=MAT[mat]; d=np.clip(n@LV,0,1)[...,None]; k=np.clip(n@RV,0,1)[...,None]; h=LV+[0,0,1]; h/=np.linalg.norm(h); s=np.clip(n@h,0,1)[...,None]**24; return tone(np.array(a)*(d*1.05+.10+.10*np.clip(n[...,1:2],0,1))+np.array(r)*k**1.5*.75+s*.22)*255
NS,NZ,WM=9,5,18
def profile(case,slope,az,mat,w):   # colours across a limb. case 0: rows across a mostly vertical limb; 1: columns across a mostly horizontal one. slope -1..1, az = depth per length -1..1
    t=(np.arange(w)+.5)/w*2-1; c=math.sqrt(max(0,1-az*az)); m=math.hypot(1,slope); a=np.array([slope/m*c,-1/m*c,az]) if case==0 else np.array([1/m*c,-slope/m*c,az]); s=np.array([1/m,slope/m,0]) if case==0 else np.array([-slope/m,-1/m,0]); f=np.cross(s,a); f*=np.sign(f[2]) if abs(f[2])>1e-6 else 1; f/=np.linalg.norm(f)+1e-9; s=s-a*(s@a); s/=np.linalg.norm(s); return shade(t[:,None]*s+np.sqrt(1-t*t)[:,None]*f,mat)
def tables():      # a table read by places from -r to r: the negative half sits 2048 words further on. fourteen such pairs, woven into each other
    RG,RT=(list(g(n,(5,),ctypes.c_int)) for n in('RG','RT')); th,nn,sq,S=g('TH',(5,2048)),g('NN',(5,2048)),g('SQ',(2048,),ctypes.c_uint16),g('S_',(1537,)); J=[("SQ",0,sq,RG[0]+2)]+[("NN",c,2*nn[c]+NB,RG[c]+2) for c in range(5)]+[("TH",c,th[c],RT[c]) for c in range(5)]; rg=np.random.default_rng(1)
    for it in range(400):
        used=np.zeros(16384,bool); pos={}; ok=True; o=sorted(range(11),key=lambda i:-J[i][3]*(1+.8*(it>0)*rg.random()))
        for i in o:
            r=J[i][3]; cs=np.concatenate([[0],np.cumsum(used)]); fr=lambda b:cs[b+r]-cs[b]; b=np.arange(0,16384-2047-1); b=b[(cs[b+r]-cs[b]==0)&(cs[np.minimum(b+2048,16384)]-cs[b+2048-r]==0)]
            if not len(b): ok=False; break
            pos[i]=int(b[0]); used[b[0]:b[0]+r]=1; used[b[0]+2048-r:b[0]+2048]=1
        if ok:
            cs=np.concatenate([[0],np.cumsum(used)]); b=np.arange(2200,16384-1537); b=b[cs[b+1537]-cs[b]==0]
            if len(b): break
    else: raise SystemExit("man: tables do not fit")
    B=np.zeros(16384,np.int64); B[b[0]:b[0]+1537]=S; T=dict(S=0x8000+2*(int(b[0])+768),TH=[0]*5,NN=[0]*5)
    for i,(n,c,t,r) in enumerate(J):
        q=np.concatenate([np.arange(r),np.arange(2048-r,2048)]); B[pos[i]+q]=t[q^1024]
        if n=="SQ": T[n]=0x8000+2*pos[i]
        else: T[n][c]=0x8000+2*pos[i]
    print("man: tables fill",(used.sum()+1537)*2,"of 32768 bytes, try",it); open(OUT+"man_t.bin","wb").write(w2(B)); return T
if __name__=="__main__":
    T=tables(); D=[w2(2*t) for t in g('DT_',(6,1024))]; E=[w2(2*t+DB) for t in g('EE',(7,1024))]; TT=[w2(2*t+DB) for t in g('TT',(7,769))]
    free=[[0x85,0x10000-19400,19000,[]],[0xd8,0x10000-14300,14000,[]],[0xda,0x10000-12000,11900,[]]]; where={}
    for nm,d in sorted([(f"D{i}",d) for i,d in enumerate(D)]+[(f"E{i}",d) for i,d in enumerate(E)]+[(f"T{i}",d) for i,d in enumerate(TT)],key=lambda q:-len(q[1])):
        for f in free:
            n=sum(len(x) for x in f[3])
            if n+len(d)<=f[2]: where[nm]=f[0]<<16|f[1]+n; f[3].append(d); break
        else: raise SystemExit("man: no room for "+nm)
    for f in free: open(OUT+f"man_x{f[0]&127:02x}.asm","w").write(f"org ${f[0]&127|0:02x}{f[1]:04x}\n incbin man_x{f[0]&127:02x}.bin\n"); open(OUT+f"man_x{f[0]&127:02x}.bin","wb").write(b"".join(f[3]))
    T['DT']=[where[f"D{i}"] for i in range(6)]; T['EE']=[where[f"E{i}"] for i in range(7)]; T['TT']=[where[f"T{i}"] for i in range(7)]; K0=0xff8000; T['K'],T['O'],T['G']=K0,K0+152,K0+190; T['BR'],T['BP'],T['BW']=0xffff00,0xffff06,0xfffc00
    # ---- one row a step: 152 weights, what he should feel, where the joints should go
    LB.refint.argtypes=[ctypes.c_void_p]*3; rows=b""; o=np.zeros(19,np.int16); d_=np.zeros(11,np.int16); AJ=[0,1,2,3,4,5,7,9]
    for t in range(STEPS):
        LB.refint(P(R[t].copy()),P(o),P(d_)); k=KI[t*8:t*8+8]+128; G=TG[t].astype(int).copy(); G[AJ]+=4*(19*16384-128*k.sum(1)); rows+=bytes(k.ravel().astype(np.uint8))+w2(o)+w2(G)
    BW=g('BW',(3,6,13,3),ctypes.c_int); blob=bytearray(0x7ff0); blob[:len(rows)]=rows; assert len(rows)<=0x7c00; x=bytes(BW.astype(np.uint8).ravel()); blob[0x7c00:0x7c00+len(x)]=x; assert len(x)<=0x2c0; blob[0x7f00:0x7f06]=w2(g('BR',(3,),ctypes.c_int)); blob[0x7f06:0x7f0c]=w2([0,234,468]); open(OUT+"man_k.bin","wb").write(bytes(blob))
    open(OUT+"man_step.asm","w").write(MC.step(T,len(THROWS))); open(OUT+"man_mind.asm","w").write(MC.control(T)); JOBS={Hp:(0,0),Ch:(20,0),Nk:(1,0),Ht:(13,0),HM:(14,0),HB:(15,0),SL:(21,3),SR_:(21,-3),EL:(9,5),HL:(10,4),ER:(11,-5),HR:(12,-4),PL:(0,1),PR:(0,-1),KL:(3,2),FL:(4,1),TL:(5,2),KR:(6,-2),FR:(7,-1),TR:(8,-2)}; open(OUT+"man_look.asm","w").write(MC.look(T,JOBS))
    # ---- how he starts: both pages, and the throws
    class Man(ctypes.Structure): _fields_=[("q",ctypes.c_int16*26),("o",ctypes.c_int16*26),("th",ctypes.c_int16*12),("om",ctypes.c_int16*12),("bad",ctypes.c_int),("di",ctypes.c_int)]
    m=Man(); LB.place(P(R[0].copy()),ctypes.byref(m)); om=list(m.om)
    lt,film=play(); print("man: goes limp at frame",lt,"table range flags",film[:,39].max(),"highest point %.0f"%(film[:,1:26:2].max()/256),"balls hit",[int(film[-1,28+3*i])-1 for i in range(len(THROWS))])
    with open(OUT+"man_dat.inc","w") as f:
        dw=lambda n,a:f.write(f"{n}: dw "+",".join(str(int(round(float(v)))&65535) for v in np.asarray(a).ravel())+"\n")
        dw("ManQ",list(m.q)); dw("ManO",list(m.o)); dw("ManTh",list(m.th)); dw("ManOm",[om[b]-om[a] for a,b in zip(MC.JA,MC.JB)]+[om[0]])
        for i,n in enumerate(("When","Dx","Y","Vx","Vy","Kind")): dw("ManT"+n,THROWS[:,i]*(2 if n in("When","Kind") else 1)+(2 if n=="Kind" else 0))
        dw("ManPA",[a*2 for a,*_ in PARTS]); dw("ManPB",[b*2 for _,b,*_ in PARTS]); dw("ManR0",[r*1489.45 for _,_,r,*_ in PARTS]); dw("ManR1",[p[3]*1489.45 for p in PARTS]); dw("ManMt",[p[4]*2 for p in PARTS]); dw("ManBi",[BIAS.get(i,0)*2*2.65*256 for i in range(len(PARTS))])
        AZ=[[int(np.clip(round(((i-16)*4+2)/p[5]*2)+2,0,4)) for i in range(32)] for p in PARTS]; dw("ManAz",np.array(AZ)*2); dw("ManSec",[round(math.hypot(1,i/16)*88) for i in range(18)])
        CAP=[[0]*12 for _ in range(WM)]
        for w in range(2,WM):
            for i in range(1,12): CAP[w][i]=int(round(2*math.sqrt(max(0,w*w/4-i*i)))) if i<w/2*.98 else 0
            CAP[w]=[c if c>=2 else 0 for c in CAP[w]]
        f.write("ManQt: db "+",".join(str(n//k) for k in range(1,17) for n in range(64))+"\n"); th=np.arange(256)*2*np.pi/256; dw("ManC",108*np.cos(th)); 
        # colours across limbs: every material, 9 slopes, 5 tilts, widths 2-17, for upright and for lying limbs
        P_=np.zeros((2,5,NS,NZ,WM),object)
        for cs in(0,1):
            for mt in range(5):
                for a in range(NS):
                    for b in range(NZ):
                        for w in range(2,WM): P_[cs,mt,a,b,w]=profile(cs,(a-4)/4,(b-2)/2*.94,mt,w)
        pals=[]; slot=[i for i in range(1,250) if not 128<=i<=191]; used=0; sl=[]
        for mt in range(5): px=np.concatenate([P_[0,mt,a,b,w] for a in range(NS) for b in range(NZ) for w in range(5,WM,2)]); pals.append(kmeans(px[::3],[46,48,48,24,18][mt])); sl.append(np.array(slot[used:used+len(pals[-1])])); used+=len(pals[-1])
        pa=np.zeros(256,int)
        for a,t in zip(pals,sl): pa[t]=to15(a)
        pa[129]=0x7fff; pa[130]=0x5ef7; OFFH=np.zeros(WM,int); OFFV=np.zeros(WM,int); h=v=0
        for w in range(2,WM): OFFH[w],OFFV[w]=h,v; h+=(w+1)//2*2; v+=2*w
        idx=lambda cs,mt,a,b,w: sl[mt][nearest(P_[cs,mt,a,b,w],pals[mt])]; bk={}; ptr=np.zeros((2,5),int); BKS=[]
        for cs,mts in((0,(0,1,2)),(0,(3,4)),(1,(0,1)),(1,(2,3)),(1,(4,))):
            o=bytearray()
            for mt in mts:
                ptr[cs,mt]=0x8000+len(o); bk[cs,mt]=len(BKS)
                for a in range(NS):
                    for b in range(NZ):
                        for w in range(2,WM):
                            c=idx(cs,mt,a,b,w); o+=bytes(int(x) for x in c)+(b"" if w%2==0 else bytes([int(c[-1])])) if cs==0 else b"".join(bytes([int(x)]*2) for x in c)
            assert len(o)<=32768,len(o); BKS.append(bytes(o))
        for i,b in enumerate(BKS): open(OUT+f"man_p{i}.bin","wb").write(b)
        dw("ManBH",ptr[0]); dw("ManBV",ptr[1]); dw("ManKH",[0xf6+bk[0,m] for m in range(5)]); dw("ManKV",[0xf6+bk[1,m] for m in range(5)]); dw("ManOH",OFFH); dw("ManOV",OFFV); dw("ManSh",[[(a*NZ+b)*h for b in range(NZ)] for a in range(NS)]); dw("ManSv",[[(a*NZ+b)*v for b in range(NZ)] for a in range(NS)])
    # ---- floor, seen by the camera: cosine in three sizes
    GS=32*SC*ZM; th=np.arange(256)*2*np.pi/256
    with open(OUT+"man_cam.inc","w") as f:
        dw=lambda n,a:f.write(f"{n}: dw "+",".join(str(int(round(v))&65535) for v in np.asarray(a).ravel())+"\n"); dw("CamC",np.cos(th)*127); dw("CamP",np.cos(th)*SC*ZM*64); dw("CamGX",np.cos(th)*GS*64); dw("CamGY",np.cos(th)*GS*.25*256)
    # ---- the painting itself, one routine for every width: rows (or pairs of columns) of the body, and the four round ends
    def st(src,dst): return f" lda.w ${src:04x},y\n sta.l ${(0x7f0000+dst)&0xffffff:06x},x\n"
    def row(w,src,dst): return "".join(st(src+o,dst+o) for o in range(0,w-1,2))+(st(src+w-2,dst+w-2) if w&1 else "")
    col=lambda w,src,dst:"".join(st(src+2*o,dst+128*o) for o in range(w))
    with open(OUT+"man_span.asm","w") as f:
        for n in("ManRowH","ManCapT","ManCapB","ManRowV","ManCapL","ManCapR"): f.write(f"{n}: dw 0,0,"+",".join(f"{n}{w}" for w in range(2,WM))+"\n")
        for w in range(2,WM):
            f.write(f"ManRowH{w}: ldx.b !adr\n.r\n"+row(w,OFFH[w],0)+" lda.b !fra\n clc\n adc.b !dfr\n sta.b !fra\n txa\n adc.b !dad\n tax\n dec.b !cn\n bne .r\n stx.b !adr\n rts\n")
            f.write(f"ManRowV{w}: lda.b !fra\n.r and.w #$ff00\n lsr\n clc\n adc.b !dad\n tax\n"+col(w,OFFV[w],0)+" inc.b !dad\n inc.b !dad\n lda.b !fra\n clc\n adc.b !dfr\n sta.b !fra\n dec.b !cn\n bne .r\n rts\n")
            cap=[(i,c) for i,c in enumerate(CAP[w]) if c]
            f.write(f"ManCapT{w}: ldx.b !cad\n"+"".join(row(c,OFFH[c],-i*128-c//2) for i,c in cap)+" rts\n"); f.write(f"ManCapB{w}: ldx.b !cad\n"+"".join(row(c,OFFH[c],(i-1)*128-c//2) for i,c in cap)+" rts\n")
            f.write(f"ManCapL{w}: ldx.b !cad\n"+"".join(col(c,OFFV[c],-i-c//2*128) for i,c in cap if i%2==0)+" rts\n"); f.write(f"ManCapR{w}: ldx.b !cad\n"+"".join(col(c,OFFV[c],i-2-c//2*128) for i,c in cap if i%2==0)+" rts\n")
    # ---- sprites, 16 x 16: two balls (red 32 x 32, dark 48 x 48), a soft blob for shadows, a dot for the floor. palettes 1 (floor, shadow), 2, 3
    ob=np.zeros((64,128),int); from statue_hue import hue15; w5=lambda c:int(c[0]|c[1]<<5|c[2]<<10)
    def ball(n,r,col,sp):
        y,x=np.mgrid[:n,:n]; c=(n-1)/2; ex,ey=(x-c)/r,(y-c)/r; e=ex*ex+ey*ey; nz=np.sqrt(np.clip(1-e,0,1)); N=np.stack([ex,-ey,nz],-1); d=np.clip(N@LV,0,1); k=np.clip(N@RV,0,1); h=LV+[0,0,1]; h/=np.linalg.norm(h); c_=tone(np.array(col)*(d[...,None]*1.1+.10)+np.array([.4,.5,.8])*k[...,None]**1.5*.7+np.clip(N@h,0,1)[...,None]**40*sp)*255; p=kmeans(c_[e<1],15); return np.where(e<1,nearest(c_,p)+1,0),p
    a,p1=ball(32,7*SC*ZM,(.95,.07,.05),.8); b,p2=ball(48,13*SC*ZM,(.10,.11,.13),.9); ob[:32,:32]=a; ob[:48,32:80]=b; y,x=np.mgrid[:8,:16]; ob[:8,80:96]=np.where(((x-7.5)/7.6)**2+((y-3.5)/3.1)**2<1,1,0); y,x=np.mgrid[:8,:8]; ob[:8,96:104]=np.where(((x-3.5)/3.6)**2+((y-3.5)/1.35)**2<1,2,0)
    open(OUT+"man_obj.bin","wb").write(b"".join(planar(ob[yy:yy+8,xx:xx+8],4) for yy in range(0,64,8) for xx in range(0,128,8)))
    pa[145]=to15(np.array([[62,50,54.]]))[0]; pa[146]=to15(np.array([[238,226,206.]]))[0]; pa[161:161+len(p1)]=to15(p1); pa[177:177+len(p2)]=to15(p2)
    open(OUT+"man_pal.bin","wb").write(words(pa)); g_=[]; TOP,HZ=28,124
    for i in range(0,196,3):
        t=(i-TOP)/(HZ-TOP); c=hue15(np.array([9.,15.,22.])*(1-t)+np.array([24.,25.,24.])*t) if i<HZ else hue15(np.array([17.,14.5,12.5])+(i-HZ)/72*np.array([7.,6.,4.5])); g_.append(bytes([3,0,0,w5(c)&255,w5(c)>>8]))
    open(OUT+"man_g.bin","wb").write(b"".join(g_)+b"\0"); mp=np.full((128,128),240); mp[40:56,40:53]=np.arange(13)[None]*16+np.arange(16)[:,None]; open(OUT+"man_m.bin","wb").write(mp.astype(np.uint8).tobytes())
