import numpy as np,sys; import clook as L
N,T=37,150; s=21.; P=L.P; C=L.C; Q=P.shape[0]; print(Q)
X=np.zeros((Q,T,13,13,3),np.float32)
for q in range(Q):
    p=P[q]; x,y,z=L.cam(p); n=L.normal(p); th=L.th; nx,ny,nz=n[...,0],n[...,1]*np.cos(th)-n[...,2]*np.sin(th),n[...,2]*np.cos(th)+n[...,1]*np.sin(th); v=nx*-.42+ny*.50+nz*.757; X[q,...,0]=(x*s)[:,::3,::3]; X[q,...,1]=(-y*s)[:,::3,::3]; X[q,...,2]=(v*14)[:,::3,::3]
ok=(np.abs(X[...,0]).max((1,2,3))<62)&(X[...,1].max((1,2,3))<48); print("kept",ok.sum(),"of",Q); X=X[ok]; Q=len(X); C[ok].astype(np.float32).tofile("/tmp/cc2.f32"); print("range",X.min((0,1,2,3)),X.max((0,1,2,3))); F=X.reshape(Q*T,-1); m=F.mean(0); A=(F-m).T@(F-m)/len(F); w,V=np.linalg.eigh(A.astype(np.float64)); w,V=w[::-1],V[:,::-1]
for K in(8,12,16,20,24): e=np.sqrt((((F[::7]-m)@V[:,:K]@V[:,:K].T+m-F[::7])**2).reshape(-1,169,3).mean((0,1))); print(K,"rms x y v",e.round(2),"energy",(w[:K].sum()/w.sum()).round(4))
np.savez('/tmp/pca.npz',m=m,V=V[:,:24],w=w[:24]); np.save('/tmp/X.npy',X)
