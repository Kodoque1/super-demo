import cv2,numpy as np,glob
from scipy.ndimage import gaussian_filter,median_filter,zoom
z=np.load('/tmp/ph/cams.npz'); Ps,C=z['P'],z['C']; g=np.load('/tmp/ph/recon.npz'); R=g['R'].copy(); cost=g['cost']; O,a,b,up,yb,dy=[g[k] for k in('O','a','b','up','yb','dy')]; NY,NA=R.shape
# patch the few places where the photos never agreed, close the crown
bad=(cost>.55); bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3)))>0; Rb=cv2.inpaint((np.clip(R,0,1)*255).astype(np.uint8),bad.astype(np.uint8),5,cv2.INPAINT_TELEA)/255.; R=np.where(bad,Rb,R)
R=gaussian_filter(R,(.7,.7),mode=('nearest','wrap'))
f=2*np.pi*np.arange(NA)/NA; rad=np.cos(f)[:,None]*a+np.sin(f)[:,None]*b; Y=yb+dy*np.arange(NY)
def geom(R):
    pt=O+up*Y[:,None,None]+R[...,None]*rad; da=np.roll(pt,-1,1)-np.roll(pt,1,1); dv=np.gradient(pt,axis=0); n=np.cross(da,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; n*=np.median(np.sign((n*rad).sum(-1))); return pt,n
pt,n=geom(gaussian_filter(R,(1.0,1.0),mode=('nearest','wrap')))
fs=sorted(glob.glob('/tmp/ph/dataset_buddha/buddha/*_c.png')); S=np.zeros((67,NY,NA,3),np.float32); Wt=np.zeros((67,NY,NA),np.float32)
for i,q in enumerate(fs):
    im=cv2.imread(q,cv2.IMREAD_REDUCED_COLOR_2).astype(np.float32)[...,::-1]; im=(im/255)**2.2; d=C[i]-pt; d/=np.linalg.norm(d,axis=-1,keepdims=True); c=(d*n).sum(-1); w=np.concatenate([pt,np.ones(pt.shape[:2]+(1,))],-1)@Ps[i].T; uv=(w[...,:2]/w[...,2:]/2-.25).astype(np.float32); s=cv2.remap(im,uv[...,0],uv[...,1],1,borderValue=(-1,-1,-1)); ok=(s[...,0]>=0)&(c>.35)&(uv.min(-1)>2)&(uv[...,0]<im.shape[1]-3)&(uv[...,1]<im.shape[0]-3); S[i]=s; Wt[i]=np.where(ok,c**3,0)
G=np.ones((67,3)); T=None
for it in range(6):
    A=S*G[:,None,None]; 
    if T is None: T=(A*Wt[...,None]).sum(0)/np.maximum(Wt.sum(0),1e-6)[...,None]
    e=np.abs(A-T).sum(-1); w=Wt*np.exp(-(e/.12)**2)+1e-9*Wt; T=(A*w[...,None]).sum(0)/np.maximum(w.sum(0),1e-12)[...,None]
    for i in range(67):
        k=w[i]>.02
        if k.sum()>500: G[i]*=np.clip(np.array([np.median(T[k][:,c]/np.maximum(A[i][k][:,c],1e-3)) for c in range(3)]),.5,2)
    G/=np.exp(np.log(G).mean(0))
print("exposure gains",G.min(0),G.max(0),"covered",(Wt.sum(0)>0).mean()); T=np.clip(T,0,1)
np.savez('/tmp/ph/model.npz',R=R,T=T,n=np.stack([n@a,n@up,n@b],-1),Y=Y,Rs=gaussian_filter(R,.6,mode=('nearest','wrap')))
