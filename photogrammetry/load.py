import cv2,numpy as np,glob,sys
fs=sorted(glob.glob('/tmp/ph/dataset_buddha/buddha/*_c.png')); im=[];Ps=[]
for f in fs:
    a=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_4); h,w=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_8).shape[:2]; im.append(a)
    P=np.array([[float(x) for x in l.split()] for l in open(f.replace('._c.png','_P.txt')) if len(l.split())==4]); Ps.append(P)
print(len(im),im[0].shape)
C=[];D=[]
for P in Ps:
    M=P[:,:3]; C.append(-np.linalg.solve(M,P[:,3])); d=M[2]*np.sign(np.linalg.det(M)); D.append(d/np.linalg.norm(d))
C=np.array(C);D=np.array(D); A=np.zeros((3,3));b=np.zeros(3)
for c,d in zip(C,D): Q=np.eye(3)-np.outer(d,d); A+=Q;b+=Q@c
X=np.linalg.solve(A,b); print("centre",X,"cam dist",np.linalg.norm(C-X,axis=1).round(2)[:20]); u,s,v=np.linalg.svd(C-C.mean(0)); print("spread",s,"\nnormal",v[2])
np.savez('/tmp/ph/cams.npz',P=np.array(Ps),C=C,D=D,X=X); cv2.imwrite('/tmp/ph.png',np.vstack([np.hstack([cv2.resize(im[i],(270,int(270*im[i].shape[0]/im[i].shape[1])))[:180] for i in range(r,r+6)]) for r in range(0,66,11)]))
