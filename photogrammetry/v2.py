import cv2,numpy as np,glob
z=np.load('/tmp/ph/cams.npz'); Ps,C,X,D=z['P'],z['C'],z['X'],z['D']; fs=sorted(glob.glob('/tmp/ph/dataset_buddha/buddha/*_c.png')); N=len(fs)
sf=cv2.SIFT_create(4000,contrastThreshold=.02); K=[]
for f in fs: g=cv2.imread(f,cv2.IMREAD_REDUCED_GRAYSCALE_2); k,d=sf.detectAndCompute(g,None); K.append((np.array([p.pt for p in k])*2,d))
pts=[]
for i in range(N):
    v=(X-C)/np.linalg.norm(X-C,axis=1,keepdims=True); a=v@v[i]; c=[j for j in np.argsort(-a) if j>i and np.cos(np.radians(35))<a[j]<np.cos(np.radians(6))][:4]
    for j in c:
        m=cv2.BFMatcher().knnMatch(K[i][1],K[j][1],k=2); g=[(p.queryIdx,p.trainIdx) for p,q in m if p.distance<.7*q.distance]
        if len(g)<10: continue
        g=np.array(g); u,w=K[i][0][g[:,0]],K[j][0][g[:,1]]; x=cv2.triangulatePoints(Ps[i],Ps[j],u.T.astype(float),w.T.astype(float)).T; x=x[:,:3]/x[:,3:]; h=np.c_[x,np.ones(len(x))]; e=0
        for P,t in((Ps[i],u),(Ps[j],w)): q=h@P.T; e=np.maximum(e,np.hypot(*(q[:,:2]/q[:,2:]-t).T))
        pts.append(x[(e<2.5)&(np.linalg.norm(x-X,axis=1)<2.2)])
p=np.concatenate(pts); print("points",len(p)); r=np.linalg.norm(p-X,axis=1); q=p[r>1.05]; rg=np.random.default_rng(0); best=(0,)
for _ in range(4000):
    a=q[rg.choice(len(q),3)]; n=np.cross(a[1]-a[0],a[2]-a[0]);
    if np.linalg.norm(n)<.05: continue
    n/=np.linalg.norm(n); k=(np.abs((q-a[0])@n)<.012).sum(); best=max(best,(k,tuple(n),tuple(a[0])),key=lambda t:t[0])
n=np.array(best[1]); a=np.array(best[2]); s=q[np.abs((q-a)@n)<.012]; c=s.mean(0); n=np.linalg.svd(s-c)[2][2]; n=n if n[1]<0 else -n; h=(X-c)@n; print("plane inliers",best[0],"of",len(q),"up",n,"centre height",h)
o=p[(p-c)@n>.03]; o=o[np.linalg.norm(o-X,axis=1)<1.4]; t=(o-X)@n; print("object pts",len(o),"height range",np.percentile(t,[1,50,99])); b=o-np.outer(t,n); ax=X.copy()
np.savez('/tmp/ph/plane.npz',up=n,h=h,pts=o)
np.save("/tmp/ph/p.npy",p)
o=[]
for i in(2,20,66,11):
    im=cv2.imread(fs[i],cv2.IMREAD_REDUCED_COLOR_4)
    for S,c_ in((p[::9],(0,255,0)),(q[::3],(0,0,255))):
        w=np.c_[S,np.ones(len(S))]@Ps[i].T; uv=(w[:,:2]/w[:,2:]/4).astype(int)
        for u in uv: cv2.circle(im,tuple(map(int,u)),2,c_,-1)
    o.append(im)
cv2.imwrite('/tmp/ph.png',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
