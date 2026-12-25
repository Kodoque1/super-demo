# 57344 pixels x 128 lamp positions -> 244 learned responses (k-means), a picture that says which response each pixel follows, and tables for the console
from lib import *; import os
NL=128; A=np.fromfile("/tmp/statue.f32" if os.path.exists("/tmp/statue.f32") else "statue.f32","<f4").reshape(H,W,NL)
tone=lambda x:(1-np.exp(-np.minimum(x,40)*.85))**(1/1.62)
D=tone(A); sm=cv2.GaussianBlur(D[...,0],(0,0),1); D=np.stack([cv2.bilateralFilter(D[...,l].astype(np.float32),5,.10,1.6) for l in range(NL)],-1)   # the last grain of the path tracer
RES=[128,129,130,131]+list(range(192,200))+list(range(208,216)); SLOT=[i for i in range(256) if i not in RES]; K=len(SLOT)
X=D.reshape(-1,NL).astype(np.float32); cv2.setRNGSeed(3); rg=np.random.default_rng(1); S=X[rg.permutation(len(X))[:26000]]
_,_,C=cv2.kmeans(S,K,None,(3,28,1e-4),1,cv2.KMEANS_PP_CENTERS)
for _ in range(6):
    d=(X**2).sum(1)[:,None]-2*X@C.T+(C**2).sum(1)[None]; a=d.argmin(1); n=np.bincount(a,minlength=K); s=np.zeros_like(C); np.add.at(s,a,X); C=np.where(n[:,None]>0,s/np.maximum(n,1)[:,None],X[rg.integers(0,len(X),K)])
order=np.argsort(C.mean(1)); C=C[order]; Ce=(C**2).sum(1)
# vector error diffusion: neighbours share their error over all 128 lamp positions at once
E=np.zeros((H+1,W+2,NL),np.float32); I=np.zeros((H,W),int)
for y in range(H):
    for x in (range(W) if y%2==0 else range(W-1,-1,-1)):
        v=D[y,x]+E[y,x+1]*.85; k=int((Ce-2*(C@v)).argmin()); I[y,x]=k; e=np.clip(v-C[k],-.25,.25); q=1 if y%2==0 else -1
        E[y,x+1+q]+=e*7/16; E[y+1,x+1-q]+=e*3/16; E[y+1,x+1]+=e*5/16; E[y+1,x+1+q]+=e/16
np.savez("/tmp/statue_vq.npz",C=C,I=I); R=C[I]; er=cv2.GaussianBlur((R-D).reshape(H,W,NL)[...,::8].astype(np.float32),(0,0),1.2); print("K",K,"rms error after the eye's blur %.4f"%np.sqrt((er**2).mean()),"raw %.4f"%np.sqrt(((R-D)**2).mean()))
idx=np.array(SLOT)[I].astype(np.uint8)
def tiles8(im): return b"".join(b"".join(bytes(int(b) for y in range(8) for b in (np.packbits(t[y]>>p&1)[0],np.packbits(t[y]>>(p+1)&1)[0])) for p in(0,2,4,6)) for t in (im[y:y+8,x:x+8] for y in range(0,H,8) for x in range(0,W,8)))
open(OUT+"statue_t.bin","wb").write(tiles8(idx)); open(OUT+"statue_m.bin","wb").write(words(list(range(896))+[0]*128))
q=np.clip(np.round(C.T*63),0,63).astype(int); T=np.zeros((NL,256),int); T[:,SLOT]=q*2                        # row = lamp position, word = offset into a colour ramp
open(OUT+"statue_l.bin","wb").write(words(T[:64])+words(T[64:]))
# colour ramps: 5 lamps x 8 strengths x 64. two lamps may share a pixel: their maxima add up to white at most
RAMP=[("warm alone",(31,27,20),(1,1,2)),("orange",(27,13,5),(0,0,0)),("azure",(4,18,26),(0,0,1)),("rose",(26,6,13),(0,0,0)),("mint",(5,25,18),(0,0,1))]
from statue_hue import hue15
o=[]
for n,m,b in RAMP:
    for s in range(8):
        for i in range(64):
            t=i/63*(s+3)/10; g=np.array([1.0,1.10,1.30]) if n=="warm alone" else np.ones(3); c=hue15(np.maximum(np.array(m)*t**g,np.array(b)*(1-t))); c=np.minimum(c,m); o.append(int(c[0]|c[1]<<5|c[2]<<10))
open(OUT+"statue_r.bin","wb").write(words(o))
# where the lamp is on screen, and whether the head hides it
px=[];py=[];vis=[]
for l in range(NL):
    a=2*math.pi*l/NL; p=np.array([1.62*math.sin(a),.90+.12*math.cos(a),(1.95 if math.cos(a)>0 else 1.38)*math.cos(a)]); z=4.1-p[2]; x=round(128+330*p[0]/z)-16; y=round(122-330*(p[1]-.05)/z)-16; px.append(x); py.append(y); vis.append(int(-32<x<256 and -22<y<224))
# the outline of the head, line by line: the lamp is a sprite, and a window hides it where it passes behind
hit=np.fromfile("/tmp/statue_mask.u8",np.uint8).reshape(H,W); wl=[]
for y in range(H):
    r=np.where(hit[y])[0]; wl.append((255,0) if len(r)==0 or y>=200 else (int(r[0]),int(r[-1])))
open(OUT+"statue_w.bin","wb").write(bytes([0xff])+bytes(v for p in wl[:127] for v in p)+bytes([0x80|97])+bytes(v for p in wl[127:] for v in p)+b"\0")
open(OUT+"statue_dat.inc","w").write("LampX: dw "+",".join(str(v&0xffff) for v in px)+"\nLampY: db "+",".join(str(v&255) for v in py)+"\nLampV: db "+",".join(map(str,vis))+"\n")
ob=np.zeros((128,128),int); f=font(); ob[32:64]=np.where(f==1,1,np.where(f==2,2,np.where(f==3,3,0))); Y,X_=np.mgrid[:32,:32]; d=np.hypot(X_-15.5,Y-15.5); b4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
g=np.clip((1-d/15.5),0,1)**1.8*6.2+np.where(d<4,3,0); ob[64:96,:32]=np.clip(np.floor(g+b4[Y%4,X_%4]),0,7).astype(int); open(OUT+"statue_obj.bin","wb").write(b"".join(planar(ob[y:y+8,x:x+8],4) for y in range(32,128,8) for x in range(0,128,8)))
if __name__=="__main__":
    ra=np.array(o).reshape(5,8,64); pal=lambda r,s,l:ra[r,s][q[l]]
    def shot(l1,r1,l2=None,r2=None): p=pal(r1,7,l1)+(pal(r2,7,l2) if r2 is not None else 0); return cv2.resize(from15(p)[I].astype(np.uint8),None,fx=2,fy=2,interpolation=0)
    cv2.imwrite("/tmp/st2.png",np.vstack([np.hstack([shot(l,0) for l in(8,28)]),np.hstack([shot(l,1,(l+64)%128,2) for l in(12,108)])])[...,::-1])
