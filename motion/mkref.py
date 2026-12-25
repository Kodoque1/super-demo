# the whole scene as one target motion: run, brake, backflip, land and stand
from ref import *
def foot(P): return np.minimum(np.minimum(P[:,4,1],P[:,7,1])-4,np.minimum(P[:,5,1],P[:,8,1])-1.5)
def near(a,b): return b+np.round((a-b)/(2*np.pi))*2*np.pi     # b moved by whole turns to lie next to a
def build(cyc=1.95,brake=28,hold=46,cut=14,fin=146):
    th,h,_=side('data/009/09_10.bvh'); th=gf(th,1.,axis=0); a,b=15,60; n=b-a; ph=np.arange(n)/n; c=th[a:b].copy(); end=near(th[a],th[b]); c-=(end-th[a])*ph[:,None]; y=gf(h[a:b,1],1,mode='wrap'); y-=(h[b,1]-h[a,1])*ph; v=177.
    P=body(c,np.stack([ph*0,y],1)); y=y-np.percentile(foot(P),12); m=int(round(cyc*n)); run=np.concatenate([c]*4)[:m]; ry=np.tile(y,4)[:m]
    fl,fh,_=side('data/088/88_01.bvh'); fl=gf(fl,1.,axis=0)[cut:fin]; fy=gf(fh[:,1],1.)[cut:fin]; fx=gf(fh[:,0],1.)[cut:fin]; F=body(fl,np.stack([fx,fy],1)); g=np.r_[foot(F)[:20],foot(F)[-25:]]; fy=fy-np.percentile(g,20)
    st=near(run[-1],fl[0]); fl=fl+(st-fl[0]); nxt=run[-1]+np.arange(1,brake+1)[:,None]*(np.concatenate([c]*4)[m]-run[-1])*np.exp(-np.arange(1,brake+1)/9.)[:,None]
    s=np.arange(1,brake+1)/(brake+1); s=s*s*(3-2*s); mid=nxt*(1-s[:,None])+(fl[0]+(np.arange(1,brake+1)-brake-1)[:,None]*(fl[1]-fl[0]))*s[:,None]; mid[:,0]-=.16*np.sin(np.pi*s)*1.; my=ry[-1]*(1-s)+fy[0]*s
    vx=np.r_[np.full(m,v),v*(1-np.arange(1,brake+1)/(brake+1))**1.3,np.gradient(fx)*60]; T=np.concatenate([run,mid,fl]); Y=np.r_[ry,my,fy]; last=T[-1:]; T=np.concatenate([T,np.repeat(last,hold,0)]); Y=np.r_[Y,np.full(hold,Y[-1])]; vx=np.r_[vx,np.zeros(hold)]
    X=np.cumsum(vx)/60; B=body(T,np.stack([X,Y],1)); f=foot(B); air=np.arange(len(T)); i0=m+brake; Y[m-2:m+brake+12]-=gf(f,1.5)[m-2:m+brake+12]; Y-=np.minimum(0,gf(np.minimum(foot(body(T,np.stack([X,Y],1))),0),1.)); return T,np.stack([X,Y],1),dict(run=m,flip=i0,n=len(T))
def table(T,H):
    w=np.gradient(T,axis=0)*60; v=np.gradient(H,axis=0)*60; k=slice(0,None,2); return np.concatenate([T[k],w[k],H[k,1:],v[k],H[k,:1]],1).astype(np.float32)
if __name__=="__main__":
    import cv2; T,H,info=build(); R=table(T,H); print(info,R.shape,'foot low',foot(body(T,H)).min().round(1)); np.savez('../gen/man_ref.npz',T=T,H=H,R=R,**info); P=body(T,H); im=[]
    for r in range(3):
        a=np.full((130,1700,3),24,np.uint8)
        for q in range(19):
            i=(r*19+q)*len(T)//57; o=np.array([q*88+44-P[i,0,0],0])
            for k,(s,b) in enumerate(SK): c=(90,200,255) if k in(5,6,7,10,11) else (255,190,90) if k>1 else (240,240,240); cv2.line(a,tuple(np.int32((P[i,s]+o)*[1,-1]+[0,118])),tuple(np.int32((P[i,b]+o)*[1,-1]+[0,118])),c,3,cv2.LINE_AA)
        cv2.line(a,(0,118),(1700,118),(80,80,80),1); im.append(a)
    cv2.imwrite('refs.png',np.vstack(im))
