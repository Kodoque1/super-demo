# which throws hit hard and are survived? python3 pick.py policy.npz 1 6000
import sys; from scene import *
c=ctl(sys.argv[1]); rg=np.random.default_rng(int(sys.argv[2])); lt,o0=play(c,[]); print('alone: limp',lt,'flags',o0[:,39].max())
HZ=120; mk=lambda t,dx,y,vx,vy,k:[t,int(dx*256),int(y*256),int(vx*256/HZ),int(vy*256/HZ),k]
def rel(o): q=o[:,:26].astype(np.int64).reshape(-1,13,2); r=q-q[:,:1]*[1,0]; return ((r+32768)%65536-32768)/256
A0=rel(o0); best=[]; N=int(sys.argv[3])
def rnd(t0,t1):
    s=1 if rg.random()<.5 else -1; t=int(rg.integers(t0,t1)); return mk(t,s*rg.uniform(85,118),rg.uniform(45,100),-s*rg.uniform(230,480)+0,rg.uniform(-60,90),0)
for n in range(N):
    a=rnd(3,16); b=rnd(20,38); a[3]+=int(177*256/120*(1 if a[1]<0 else .3)); b[3]+=int(177*256/120*(1 if b[1]<0 else .3)); b[5]=1; lt,o=play(c,[a,b]); h=o[-1,[28,31]]-1
    hs=(o[:,28].max()-1,o[:,31].max()-1)
    if lt>=0 or min(hs)<=0 or o[:,39].max(): continue
    d=np.abs(rel(o)-A0).max(2)[:,1:].mean(1); da,db=d[:44].max(),d[44:116].max(); best.append((min(da,8)+min(db,10),da,db,a,b,hs))
best.sort(key=lambda x:-x[0]); print(len(best),'survive both of',N)
for b in best[:8]: print('%.1f  %.1f %.1f'%b[:3],b[3:])
import pickle; pickle.dump(best[:200],open('best.pkl','wb'))
