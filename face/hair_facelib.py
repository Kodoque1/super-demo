import numpy as np, ctypes, json, cv2
M=dict(np.load('/tmp/ict/face.npz')); F=M['F'].astype(np.int32); G=M['g']; LM=json.load(open('/tmp/ict/obj/vi.json'))['idx_to_landmark_verts']; lib=ctypes.CDLL('/tmp/ict/ras.so')
def ras(v,t,W,H):
    v=np.ascontiguousarray(v,np.float32); t=np.ascontiguousarray(t,np.int32); z=np.empty((H,W),np.float32); i=np.empty((H,W),np.int32); b=np.empty((H,W,2),np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); lib.ras(p(v),p(t),len(t),W,H,p(z),p(i),p(b)); return z,i,b
def vnorm(V,F=F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); o=np.zeros_like(V); [np.add.at(o,F[:,k],n) for k in range(3)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def rot(y,p,r=0):
    c,s=np.cos(y),np.sin(y); A=np.array([[c,0,s],[0,1,0],[-s,0,c]]); c,s=np.cos(p),np.sin(p); B=np.array([[1,0,0],[0,c,-s],[0,s,c]]); c,s=np.cos(r),np.sin(r); C=np.array([[c,-s,0],[s,c,0],[0,0,1]]); return C@B@A
def person(w): return G+sum(M[f'identity{i:03d}']*x for i,x in enumerate(w))
def proj(V,W,H,s,cx=0.,cy=-1.): return np.stack([W/2+(V[:,0]-cx)*s,H/2-(V[:,1]-cy)*s,V[:,2]*s],-1)
def lerp(A,i,b,F=F): t=F[np.maximum(i,0)]; u,w=b[...,:1],b[...,1:]; return A[t[...,0]]*(1-u-w)+A[t[...,1]]*u+A[t[...,2]]*w
def visible(V,N,F,dirs,res=512):       # how much of each direction each vertex sees: shadow maps
    o=np.zeros((len(dirs),len(V)),np.float32); c=V.mean(0); R=np.abs(V-c).max()*1.5
    for k,d in enumerate(dirs):
        d=d/np.linalg.norm(d); a=np.cross(d,[0,1,.01]); a/=np.linalg.norm(a); b=np.cross(d,a); P=np.stack([(V-c)@a,(V-c)@b,(V-c)@d],-1); q=np.stack([(P[:,0]/R+1)*res/2,(P[:,1]/R+1)*res/2,P[:,2]],-1); z,_,_=ras(q,F,res,res); ix=np.clip(q[:,0].astype(int),0,res-1); iy=np.clip(q[:,1].astype(int),0,res-1); o[k]=(P[:,2]+.40>z[iy,ix]-0.0)*1.
    return o
def fib(n): i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; return np.stack([np.sin(ph)*np.cos(th),np.cos(ph),np.sin(ph)*np.sin(th)],-1)
