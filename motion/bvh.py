import numpy as np,glob,sys
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); o,z=np.ones_like(a),np.zeros_like(a)
    return np.stack({'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax],-1).reshape(a.shape+(3,3))
def load(f):
    J=[];st=[];tok=iter(open(f,encoding='latin1').read().split()); chan=[]
    for t in tok:
        if t in('ROOT','JOINT','End'): n=next(tok); J.append([n if t!='End' else J[st[-1]][0]+'_end',st[-1] if st else -1,None,[]])
        elif t=='{': st.append(len(J)-1)
        elif t=='}': st.pop()
        elif t=='OFFSET': J[st[-1]][2]=np.array([float(next(tok)) for _ in range(3)])
        elif t=='CHANNELS': k=int(next(tok)); J[st[-1]][3]=[next(tok) for _ in range(k)]
        elif t=='MOTION': break
    next(tok); n=int(next(tok)); next(tok);next(tok); dt=float(next(tok)); M=np.array([float(x) for x in tok]).reshape(n,-1); P={};R={};i=0
    for k,(nm,pa,of,ch) in enumerate(J):
        r=np.broadcast_to(np.eye(3),(n,3,3)); p=np.broadcast_to(of,(n,3)).copy()
        for c in ch:
            if c.endswith('position'): p[:,'XYZ'.index(c[0])]=M[:,i] if pa<0 else p[:,'XYZ'.index(c[0])]
            else: r=r@rot(c[0],np.radians(M[:,i]))
            i+=1
        if pa<0: P[k],R[k]=p,r
        else: P[k]=P[pa]+np.einsum('nij,nj->ni',R[pa],p); R[k]=R[pa]@r
    return {J[k][0]:P[k] for k in P},dt
if __name__=="__main__":
    fs=sorted(glob.glob('/tmp/mc/c/data/**/*.bvh',recursive=True)); P,dt=load(fs[0]); print(fs[0],dt,list(P)); print({k:v[60].round(1) for k,v in P.items() if k in('Hips','Head','LeftFoot','RightHand','LeftHand','Spine1')})
