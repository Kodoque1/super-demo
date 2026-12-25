# motion capture -> a flat man seen from the side: directions of 12 sticks, place of the hips. 60 a second, in dots (78 dots tall)
import numpy as np,bvh
from scipy.ndimage import gaussian_filter1d as gf
PT=['hip','neck','head','kneL','ankL','toeL','kneR','ankR','toeR','elbL','hanL','elbR','hanR']; SK=[(0,1),(1,2),(0,3),(3,4),(4,5),(0,6),(6,7),(7,8),(1,9),(9,10),(1,11),(11,12)]; LEN=np.array([24,12,19,19,9,19,19,9,13,12,13,12.])
def side(f,t0=0,t1=None,face=None):
    P,dt=bvh.load(f); dt=1/60 if '/088/' in f else dt; s=max(1,int(round(1/60/dt))); Q={k:v[::s] for k,v in P.items()}; n=len(Q['Hips']); hip=(Q['LeftUpLeg']+Q['RightUpLeg'])/2; J=dict(hip=hip,neck=(Q['LeftArm']+Q['RightArm'])/2*.5+Q['Neck1']*.5,head=Q['Head_end'],kneL=Q['LeftLeg'],ankL=Q['LeftFoot'],toeL=Q['LeftToeBase'],kneR=Q['RightLeg'],ankR=Q['RightFoot'],toeR=Q['RightToeBase'],elbL=Q['LeftForeArm'],hanL=Q['LeftHand'],elbR=Q['RightForeArm'],hanR=Q['RightHand'])
    ac=(Q['LeftUpLeg']-Q['RightUpLeg'])*[1,0,1]; sl=slice(int(t0*60),n if t1 is None else int(t1*60)); a=ac[sl]; a=a/np.linalg.norm(a,axis=1,keepdims=True); a=a[:max(6,len(a)//6)].mean(0) if face is None else a.mean(0); a/=np.linalg.norm(a); fw=np.cross(a,[0,1,0]); fw/=np.linalg.norm(fw)
    X=np.stack([np.stack([J[k][sl]@fw,J[k][sl][:,1]],-1) for k in PT],1); d=np.stack([X[:,b]-X[:,a_] for a_,b in SK],1); L3=np.stack([np.linalg.norm((J[PT[b]]-J[PT[a_]])[sl],axis=1) for a_,b in SK],1); sc=78/ (np.median(L3,0)[[0,1,2,3]].sum()+4/78*31.) 
    th=np.unwrap(np.arctan2(d[...,0],-d[...,1]),axis=0)   # 0 = hanging down, + = forward
    return th,X[:,0]*sc,np.linalg.norm(d,axis=-1)/L3
def body(th,hip):
    P=np.zeros((len(th),13,2)); P[:,0]=hip
    for k,(a,b) in enumerate(SK): P[:,b]=P[:,a]+LEN[k]*np.stack([np.sin(th[:,k]),-np.cos(th[:,k])],-1)
    return P
if __name__=="__main__":
    import cv2; rows=[]
    for f,t0,t1 in(('088/88_01',0,1.7),('088/88_02',2.0,4.0),('090/90_33',2.6,4.6),('090/90_34',2.2,4.2),('090/90_35',2.0,4.0),('090/90_11',0,1.5),('090/90_08',.3,2.3)):
        th,h,fl=side(f'data/{f}.bvh',t0,t1); P=body(th,h); P[...,0]-=P[0,0,0]; low=P[...,1].min(); im=np.full((130,1500,3),24,np.uint8); n=len(P); step=max(1,n//16); 
        for q,i in enumerate(range(0,n,step)):
            if q*88>1420: break
            o=np.array([q*88+44-P[i,0,0],0]); 
            for k,(a,b) in enumerate(SK): c=(90,200,255) if k in(5,6,7,10,11) else (255,190,90) if k>1 else (240,240,240); cv2.line(im,tuple(np.int32((P[i,a]+o)*[1,-1]+[0,118+low])),tuple(np.int32((P[i,b]+o)*[1,-1]+[0,118+low])),c,3,cv2.LINE_AA)
        cv2.putText(im,f"{f[4:]}  dx {P[-1,0,0]-P[0,0,0]:.0f} dots",(4,12),0,.42,(0,255,255),1); rows.append(im)
    cv2.imwrite('flips.png',np.vstack(rows))
