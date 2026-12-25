import cv2,numpy as np,glob,subprocess
from scipy.ndimage import median_filter,gaussian_filter
NA,NY,NR=384,288,48
z=np.load('/tmp/ph/cams.npz'); Ps,C,X=z['P'],z['C'],z['X']; pl=np.load('/tmp/ph/plane.npz'); up=pl['up']; h=float(pl['h']); p=np.load('/tmp/ph/p.npy')
t=(p-X)@up; q=p-X-np.outer(t,up); m=(t>-h+.03)&(t<1.12)&(np.linalg.norm(q,axis=1)<.95); p=p[m]; t=t[m]
a=np.cross(up,[0,0,1.]); a/=np.linalg.norm(a); b=np.cross(up,a); u,v=(p-X)@a,(p-X)@b; lo=(t>-h+.1)&(t<.8); cu,cv=[(np.percentile(w[lo],2)+np.percentile(w[lo],98))/2 for w in(u,v)]; O=X+a*cu+b*cv; print("axis shift",cu,cv)
top=1.10; yb=top; dy=-(top+h)/NY       # rows go down
def norm(R):
    f=2*np.pi*np.arange(NA)/NA; Y=yb+dy*np.arange(NY)[:,None]; rad=np.cos(f)[:,None]*a+np.sin(f)[:,None]*b; pt=O+up*Y[...,None]+R[...,None]*rad; da=np.roll(pt,-1,1)-np.roll(pt,1,1); dv=np.gradient(pt,axis=0); n=np.cross(da,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; s=np.median(np.sign((n*rad).sum(-1))); return n*s,pt
rr=np.hypot(u-cu,v-cv); fi=np.round(np.arctan2(v-cv,u-cu)/(2*np.pi)*NA).astype(int)%NA; yi=np.round((t-yb)/dy).astype(int); ok=(yi>=0)&(yi<NY)
H=np.full((NY//8,NA//12),np.nan)
for y in range(NY//8):
    for f in range(NA//12):
        s=rr[ok&(yi//8==y)&(fi//12==f)]
        if len(s)>=3: H[y,f]=np.percentile(s,55)
print("empty bins",np.isnan(H).mean())
W=np.pad(H,((0,0),(8,8)),mode='wrap')
for _ in range(60):
    k=np.isnan(W)
    if not k.any(): break
    Q=np.pad(W,1,constant_values=np.nan); st=np.stack([Q[1+i:Q.shape[0]-1+i,1+j:Q.shape[1]-1+j] for i in(-1,0,1) for j in(-1,0,1)]); W=np.where(k,np.nanmean(st,0),W)
W=median_filter(W,3); R=cv2.resize(np.pad(W,1,mode='edge').astype(np.float32),None,fx=12,fy=8,interpolation=1)[8:-8,12:-12][:,96:-96]; print(R.shape)
G=[cv2.imread(f,cv2.IMREAD_REDUCED_GRAYSCALE_2) for f in sorted(glob.glob('/tmp/ph/dataset_buddha/buddha/*_c.png'))]
for it,(sm,st) in enumerate(((6,.008),(2.5,.004),(1.2,.0025))):
    R=gaussian_filter(R,(sm,sm),mode=('nearest','wrap')).astype(np.float32); n,_=norm(R)
    open('/tmp/ph/in.bin','wb').write(np.array(G[0].shape[::-1],np.int32).tobytes()+np.r_[O,a,b,up,yb,dy,st].astype(np.float64).tobytes()+Ps.astype(np.float64).tobytes()+C.astype(np.float64).tobytes()+R.tobytes()+n.astype(np.float32).tobytes()+b"".join(g.tobytes() for g in G)); subprocess.run(['/tmp/sweep','/tmp/ph/in.bin','/tmp/ph/out.bin'],check=True)
    o=np.fromfile('/tmp/ph/out.bin','<f4').reshape(NY,NA,2); print(it,"median disagreement",np.median(o[...,1])); r=np.pad(o[...,0],((0,0),(8,8)),mode='wrap'); r=median_filter(r,5 if it<2 else 3)[:,8:-8]; R=np.clip(r,.02,1).astype(np.float32)
np.savez('/tmp/ph/recon.npz',R=R,cost=o[...,1],O=O,a=a,b=b,up=up,yb=yb,dy=dy)
n,pt=norm(gaussian_filter(R,.8,mode=('nearest','wrap'))); cv2.imwrite('/tmp/ph.png',np.hstack([np.clip((R-.1)/.8,0,1)*255,np.clip((n@up)*.5+.5,0,1)*255,o[...,1]*255]))
