# add the heavy ball that ends it, write gen/man_pol.npz. python3 pick2.py 0
import sys,pickle; from scene import *
c=ctl('policy.npz'); B=pickle.load(open('best.pkl','rb')); rg=np.random.default_rng(5)
B=[b for b in B if (b[3][1]>0)!=(b[4][1]>0)]; B.sort(key=lambda b:-(min(b[1],14)+min(b[2],16))); print([('%.1f %.1f'%b[1:3],b[3],b[4]) for b in B[:4]])
bi=int(sys.argv[1]); a,b=B[bi][3],B[bi][4]; res=[]
for n in range(3000):
    s=1 if rg.random()<.5 else -1; t=int(rg.integers(100,108)); g=[t,int(s*rg.uniform(95,120)*256),int(rg.uniform(40,75)*256),int(-s*rg.uniform(380,620)*256/120),int(rg.uniform(0,90)*256/120),2]; lt,o=play(c,[a,b,g])
    if lt<200 or lt>240 or o[:,39].max(): continue
    q=o[:,:26].astype(int).reshape(-1,13,2); y=q[-1,:,1].max()/256; fly=q[lt-8:lt+30,0,1].max()/256; sp=abs(((q[lt+20,1,0]-q[lt-10,1,0]+32768)%65536-32768)/256); x=((q[-1,:,0]-q[-1,0,0]+32768)%65536-32768)/256; res.append((sp+fly-2*max(0,y-16)-(40 if lt>250 else 0),lt,y,sp,fly,g,x.min(),x.max()))
res.sort(key=lambda r:-r[0]); print(len(res)); [print('%.0f limp %d top at end %.0f thrown %.0f high %.0f'%r[:5],r[5],'%.0f %.0f'%r[6:]) for r in res[:6]]
np.savez('../gen/man_pol.npz',K=c[0].astype(np.int8),G=c[1],throws=np.array([a,b,res[0][5]],np.int32))
