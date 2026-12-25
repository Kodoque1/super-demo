# the stone head as loose pieces: the splats that are visible face on, each tied to two of 128 bodies that the console moves by itself (one body per region of the head, one of 64 random ones)
from lib import *; import head as Hd
z=np.load("/tmp/head.npz"); C1,C2,mat,sec,r,row=z["C1"],z["C2"],z["mat"],z["sec"],z["r"],z["row"]; TH=0x36; rg=np.random.default_rng(3)
slot=np.array([i for i in range(1,256) if not 128<=i<=132]); im={}; L=[]
own=np.full((120,64),-1); pr=z["pr"]
for g in Hd.ORD:
    s=(g+TH)%256; front=-Hd.LOD<=g<Hd.LOD
    for p in((1,0) if front else (1,)):
        q=np.where((sec==s)&(pr==p))[0]; q=q[np.argsort(row[q],kind="stable")]
        for i in q:
            x=int(np.clip(32+Hd.SXx(g,r[i]),1,63)); y=int(row[i]+Hd.SXy(g,r[i])); k=len(L); L.append((x-1,y if front else y-1,2 if front else 3,int(slot[C1[g+64,mat[i]]])|int(slot[C2[g+64,mat[i]]])<<8))
            own[L[-1][1]+8:L[-1][1]+8+L[-1][2],x-1:x+1]=k
seen=np.unique(own[own>=0]); P=[L[k] for k in seen]; print("pieces",len(P),"of",len(L))
xy=np.array([[p[0]+1,p[1]+1] for p in P],float); _,ca,ce=cv2.kmeans(xy.astype(np.float32),64,None,(3,50,.1),3,cv2.KMEANS_PP_CENTERS); ca=ca.ravel(); cb=rg.integers(0,64,len(P))
B0=0x3000; BIAS=128*44+40; code=[[],[]]; half=len(P)//2
for n,(x,y,h,c) in enumerate(P):
    base=B0+(y+1)*128+x+32-2*BIAS; assert base>=0; code[n>=half].append(f" lda.w #{base}\n adc.w $0c00+{ca[n]*2}\n adc.w $0c80+{cb[n]*2}\n tax\n lda.w #{c}\n"+"".join(f" sta.l $7f0000+{j*128},x\n" for j in range(h)))
open(OUT+"blast0.asm","w").write("Blast0:\n clc\n"+"".join(code[0])+" jml Blast1|$800000\n"); open(OUT+"blast1.asm","w").write("Blast1:\n"+"".join(code[1])+" rtl\n")
# where each body sits (from the middle of the head) and the push it gets from a charge a little below the nose
hx=np.r_[ce[:,0]-32,rg.normal(size=64)*14]; hy=np.r_[ce[:,1]-43,rg.normal(size=64)*18]; dx,dy=hx-2,hy-6; d=np.hypot(dx,dy)+9; v=np.r_[np.full(64,40.),np.full(64,17.)]*(.75+.5*rg.random(128)); vx=dx/d*v/d**.35*1.0; vy=dy/d*v/d**.35*1.05-np.r_[np.full(64,1.6),np.zeros(64)]
with open(OUT+"blast_dat.inc","w") as f:
    dw=lambda n,a:f.write(f"{n}: dw "+",".join(str(int(round(float(q)))&65535) for q in a)+"\n"); dw("BlHx",hx*256); dw("BlHy",hy*256); dw("BlVx",vx*256); dw("BlVy",vy*256); f.write(f"!BLB = {BIAS}\n")
