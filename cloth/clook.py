import numpy as np,cv2
N=37;T=150; P=np.fromfile('/tmp/cl.f32','<f4').reshape(-1,T,N,N,3); C=np.fromfile('/tmp/cc.f32','<f4').reshape(-1,T,4); th=np.radians(22)
def cam(p): x,y,z=p[...,0],p[...,1],p[...,2]; return x,y*np.cos(th)-z*np.sin(th),z*np.cos(th)+y*np.sin(th)
def normal(p): a=np.gradient(p,axis=-2); b=np.gradient(p,axis=-3); n=np.cross(b,a); return n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9)
def draw(p,s=60,W=300,H=300):
    x,y,z=cam(p); n=normal(p); im=np.zeros((H,W,3),np.uint8)+20; nx,ny,nz=n[...,0],n[...,1]*np.cos(th)-n[...,2]*np.sin(th),n[...,2]*np.cos(th)+n[...,1]*np.sin(th); f=np.sign(nz); sh=np.clip((nx*-.45+ny*.55+nz*.7)*f,0,1); sp=np.clip((nx*-.25+ny*.45+nz*.86)*f,0,1)**24
    q=[(z[j:j+2,i:i+2].mean(),j,i) for j in range(N-1) for i in range(N-1)]; q.append((0,-1,0)); cy=H*.42
    for d,j,i in sorted(q):
        if j<0: cv2.circle(im,(W//2,int(cy)),int(s*.985),(60,140,200),-1,cv2.LINE_AA); continue
        c=sh[j:j+2,i:i+2].mean(); k=sp[j:j+2,i:i+2].mean(); pt=np.array([[W/2+x[a,b]*s,cy-y[a,b]*s] for a,b in((j,i),(j,i+1),(j+1,i+1),(j+1,i))]); cv2.fillConvexPoly(im,(pt*16).astype(np.int32),tuple(float(v) for v in np.clip(np.array([90,30,200])*(.15+.95*c)+230*k,0,255)),cv2.LINE_AA,4)
    return im
if __name__=="__main__": cv2.imwrite('/tmp/cl.png',np.vstack([np.hstack([draw(P[q,t]) for t in(6,12,20,40,70,100)]) for q in(0,1)]))
