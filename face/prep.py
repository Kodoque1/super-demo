# from the parametric head to small picture tiles that know how they move: rest place, depth, and a shift for every expression
from shade import *
W,H,SSN=128,88,4; SC=128/128*5.0*.86*1.12; CX,CY=0.,.15; RW=lambda y:ss(-13.5,-7.5,y); ZP=-1.0
SH=dict(blinkL=('eyeBlink_L',),blinkR=('eyeBlink_R',),smile=('mouthSmile_L','mouthSmile_R','cheekSquint_L','cheekSquint_R'),jaw=('jawOpen',),brow=('browInnerUp_L','browInnerUp_R','browOuterUp_L','browOuterUp_R'),funnel=('mouthFunnel','mouthPucker'),upper=('mouthUpperUp_L','mouthUpperUp_R')); NAMES=list(SH)
R0=lifted(P0,vnorm(P0,F)); D={k:sum(X[n].astype(float) for n in v) for k,v in SH.items()}
def screen(V,yaw=0.,pitch=0.):
    r=RW(V[:,1]); ze=(V[:,2]-ZP)*r; xe=V[:,0]*r; x=V[:,0]+xe*(np.cos(yaw)-1)+ze*np.sin(yaw); z=V[:,2]+ze*(np.cos(yaw)-1)-xe*np.sin(yaw); y=V[:,1]-ze*np.sin(pitch); return np.stack([W/2+(x-CX)*SC,H/2-(y-CY)*SC,z],-1)
grp=lambda a,b:(F.min(1)>=a)&(F.max(1)<b)
SKIN=F[grp(0,11248)]; INS=F[grp(11248,13294)|grp(14062,21451)]; EYE=F[grp(13294,14062)|grp(21451,24591)]
VW=[('skin',SKIN,{},0,0,1.),('skin',SKIN,dict(blinkL=1,blinkR=1),0,0,.80),('skin',SKIN,dict(jaw=.8,upper=.5),0,0,.62),('skin',SKIN,{},.45,0,.70),('skin',SKIN,{},-.45,0,.70),('in',INS,dict(jaw=.9,upper=.5),0,0,1.),('eye',EYE,{},0,0,1.),('wht',EYE,{},0,0,1.)]
def posed(w): return R0+sum(D[k]*x for k,x in w.items()) if w else R0.copy()
def area(P,T): a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; return -((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
Pr=[screen(posed(w),y,p) for _,_,w,y,p,_ in VW]; own=np.argmax([area(Pr[i],SKIN)*VW[i][5] for i in range(5)],0)
rest=screen(R0); DS=np.stack([(screen(R0+D[k])-rest)[:,:2] for k in NAMES],1); ZE=(R0[:,2]-ZP)*RW(R0[:,1]); XE=R0[:,0]*RW(R0[:,1])
MG=12; W2,H2=W+2*MG,H+2*MG
T=dict(b=[],ze=[],xe=[],z=[],d=[],col=[],ok=[],lay=[],vis=[],nr=[],vy=[])
for vi,(lay,tri,w,yaw,pit,_) in enumerate(VW):
    nt=len(tri); tri=np.concatenate([tri,INS,EYE]) if lay=='skin' else tri
    P=Pr[vi].copy(); fr=area(P,tri)>0; mine=np.arange(len(tri))<nt; tri,mine,oi=tri[fr],mine[fr],np.where(fr)[0]; P[:,:2]+=MG; q=P.copy(); q[:,:2]*=SSN; z,i,b=ras(q,tri,W2*SSN,H2*SSN); val=(i>=0)&mine[np.maximum(i,0)]; c,_=shade(None,i,b,tri,blank=lay=='wht'); c=np.where(val[...,None],tone(np.nan_to_num(c)),0); t=tri[np.maximum(i,0)]; att=lambda A:A[t[...,0]]*(1-b[...,:1]-b[...,1:])+A[t[...,1]]*b[...,:1]+A[t[...,2]]*b[...,1:]
    A=np.concatenate([rest[:,:2]+MG-P[:,:2],ZE[:,None],XE[:,None],R0[:,2:3],DS.reshape(len(rest),-1)],1); a=np.where(val[...,None],np.nan_to_num(att(A)),0); ow=val&((own[np.minimum(oi[np.maximum(i,0)],len(own)-1)]==vi) if lay=='skin' else True)
    cells=lambda M:M.reshape(H2,SSN,W2,SSN,-1).transpose(0,2,1,3,4).reshape(H2,W2,SSN*SSN,-1); v4=cells(val[...,None])[...,0]; cov=v4.mean(-1); col=(cells(c)*v4[...,None]).sum(2)/np.maximum(v4.sum(-1),1)[...,None]; a4=cells(a); prefer=np.where(v4,0,99)+np.array([abs(j-1.5)+abs(k-1.5) for j in range(SSN) for k in range(SSN)]); ce=prefer.argmin(-1); at=np.take_along_axis(a4,ce[...,None,None],2)[:,:,0]
    V_=cov>=.5; O=V_&(cells(ow[...,None])[...,0].mean(-1)>.12); done=np.zeros((H2,W2),bool)
    def same(p,q): return V_[q] and abs(at[p][2:4]-at[q][2:4]).max()<2.2 and abs(at[p][5:]-at[q][5:]).max()<1.3 and abs(at[p][:2]-at[q][:2]).max()<1.6
    def near(p,q): return V_[q] and abs(at[p][2:4]-at[q][2:4]).max()<3.5 and abs(at[p][5:]-at[q][5:]).max()<3.2 and abs(at[p][:2]-at[q][:2]).max()<4
    def add(y,x,nr):
        core=[(y+j,x+k) for j in range(nr) for k in(0,1)]; m=np.mean([at[p] for p in core],0); tx=np.zeros((4,4,3)); ok=np.zeros((4,4),bool); r=core[0]
        for j in range(4 if vi!=1 else nr):
            for k in range(4):
                p=(y+j,x+k)
                if p[0]<H2 and p[1]<W2 and (p in core or (V_[p] and cov[p]>.9 and all(near(q_,p) for q_ in core))): tx[j,k]=col[p]; ok[j,k]=1
        T['b'].append((x-MG+m[0],y-MG+m[1])); T['ze'].append(m[2]); T['xe'].append(m[3]); T['z'].append(m[4]); T['d'].append(m[5:].reshape(-1,2)); T['col'].append(tx); T['ok'].append(ok); T['lay'].append(dict(wht=0,eye=1,**{'in':2}).get(lay,3)); T['vis'].append(vi); T['vy'].append(y-MG); T['nr'].append(nr)
        for p in core: done[p]=1
    for y in range(0,H2-1,2) if vi!=1 else ():
        for x in range(0,W2-1,2):
            c4=[(y,x),(y,x+1),(y+1,x),(y+1,x+1)]
            if any(O[p] for p in c4) and all(V_[p] for p in c4) and all(same(p,q_) for p in c4 for q_ in c4): add(y,x,2)
    for y in range(H2):
        for x in range(W2):
            if O[y,x] and not done[y,x]:
                for x_ in(x,x-1):
                    if 0<=x_<W2-1 and V_[y,x_] and V_[y,x_+1] and same((y,x_),(y,x_+1)): add(y,x_,1); break
o={k:np.array(v) for k,v in T.items()}; eb=o['lay']==1; ga=np.zeros((len(eb),2,2)); ga[eb]=np.array([[1.,0],[0,1.]])*SC*1.; o['d']=np.concatenate([o['d'],ga],1); o['names']=np.array(NAMES+['gx','gy']); o['sc']=np.array(SC)
print({k:v.shape for k,v in o.items()},np.bincount(o['vis'])); f16=lambda v:np.round(v,3).astype(np.float32)
keep=(o['b'][:,1]<96)&(o['b'][:,1]>-14); np.savez_compressed('../gen/face_tiles.npz',names=o['names'],sc=o['sc'],col=np.clip(np.round(o['col'][keep]),0,255).astype(np.uint8),ok=o['ok'][keep],lay=o['lay'][keep].astype(np.uint8),nr=o['nr'][keep].astype(np.uint8),vis=o['vis'][keep].astype(np.uint8),vy=o['vy'][keep].astype(np.int16),**{k:f16(o[k][keep]) for k in('b','ze','xe','z','d')})
