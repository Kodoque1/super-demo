# the network that moves the silk: 16 numbers now + 16 speeds + how the ball moves -> 24 hidden -> the next 16 numbers. trained on 260 simulated drapes, through its own mistakes (long rollouts)
import numpy as np,jax,jax.numpy as jnp,time,sys
K,Hd=16,24; z=np.load('/tmp/pca.npz'); X=np.load('/tmp/X.npy'); Q,T=X.shape[:2]; m,V=z['m'],z['V'][:,:K]; Z=((X.reshape(Q*T,-1)-m)@V).reshape(Q,T,K).astype(np.float32); sg=np.sqrt(z['w'][:K]).astype(np.float32); sv=Z[:,1:]-Z[:,:-1]; sv=np.sqrt((sv**2).mean((0,1))); C=np.fromfile('/tmp/cc2.f32','<f4').reshape(Q,T,4); print("sigma",sg.round(1),"\nspeed",sv.round(1))
Zn=jnp.array(Z/sg); rr=np.where(sv/sg>.09,1/8,1/16).astype(np.float32); r=jnp.array(rr); print('speed units',rr); U=jnp.array(np.concatenate([C[:,:,2:],np.concatenate([C[:,1:,2:],C[:,-1:,2:]],1)],-1)/np.array([3,1.7,3,1.7]))
def init(k): k=jax.random.split(k,3); return dict(a=jax.random.normal(k[0],(2*K+4,Hd))*.12,b=jnp.zeros(Hd)+.3,c=jax.random.normal(k[1],(Hd,K))*.02,d=jnp.zeros(K),e=jnp.zeros((4,K)),g=jnp.zeros(K))
def ste(x,s): return x+jax.lax.stop_gradient(jnp.round(x*s)/s-x)
def step(p,zz,zp,u,q=True):
    v=zz-zp; i=jnp.concatenate([jnp.clip(zz,-3.96,3.96),jnp.clip(v/r,-3.96,3.96),jnp.clip(u,-3.96,3.96)],-1); i=ste(i,32) if q else i; wa=ste(jnp.clip(p['a'],-.98,.98),64); h=jnp.clip(i@wa+p['b'],0,3.96); h=ste(h,32) if q else h; wc=jnp.clip(p['c'],-.98,.98); return zz+.875*v+(h@ste(wc,64)+p['d'])*r
def roll(p,z0,z1,us):
    def f(s,u): n=step(p,s[1],s[0],u); return (s[1],n),n
    return jax.lax.scan(f,(z0,z1),us)[1]
W=jnp.array(sg/sg.max())
def loss(p,z0,z1,us,tg): o=roll(p,z0,z1,us); d=(o-tg)*W; dv=((o[1:]-o[:-1])-(tg[1:]-tg[:-1]))*W; return jnp.mean(jnp.sum(jnp.abs(d),-1))+2*jnp.mean(jnp.sum(jnp.abs(dv),-1))
def mk(L,lr):
    @jax.jit
    def up(p,mo,ve,t,z0,z1,us,tg):
        l,g=jax.value_and_grad(loss)(p,z0,z1,us,tg); n=jnp.sqrt(sum(jnp.sum(x**2) for x in jax.tree.leaves(g))); g=jax.tree.map(lambda x:x*jnp.minimum(1,1/(n+1e-9)),g); mo=jax.tree.map(lambda a,b:.9*a+.1*b,mo,g); ve=jax.tree.map(lambda a,b:.999*a+.001*b*b,ve,g); return jax.tree.map(lambda a,m_,v_:a-lr(t)*(m_/(1-.9**t))/(jnp.sqrt(v_/(1-.999**t))+1e-8),p,mo,ve),mo,ve,l
    return up
rg=np.random.default_rng(0); p=init(jax.random.PRNGKey(1)); tr=np.arange(Q-20); Zh=np.array(Zn); Uh=np.array(U); t0=time.time()
for L,n,lr0 in((8,8000,3e-3),(24,10000,2e-3),(80,12000,1.2e-3)):
    mo=jax.tree.map(jnp.zeros_like,p); ve=jax.tree.map(jnp.zeros_like,p); up=mk(L,lambda t:lr0*jnp.minimum(1,t/200)*(.5+.5*jnp.cos(jnp.pi*t/n)*.96)); B=96 if L<64 else 48
    for t in range(1,n+1):
        q=rg.choice(tr,B); s=np.where(rg.random(B)<.25,0,rg.integers(0,T-L-2,B)); ix=s[:,None]+np.arange(L+2); z_=Zh[q[:,None],ix]; nz=rg.normal(size=(2,B,K)).astype(np.float32)*.01; p,mo,ve,l=up(p,mo,ve,t,jnp.array(z_[:,0]+nz[0]),jnp.array(z_[:,1]+nz[0]+nz[1]*.3),jnp.array(Uh[q[:,None],ix[:,1:-1]]).transpose(1,0,2),jnp.array(z_[:,2:]).transpose(1,0,2))
    print("rollout",L,"loss %.3f"%l,"%.0fs"%(time.time()-t0),flush=True)
    te=np.arange(Q-20,Q); o=np.array(roll(p,Zn[te,0],Zn[te,1],U[te,1:-1].transpose(1,0,2))).transpose(1,0,2); e=np.sqrt((((o-Zh[te,2:])*sg)**2).sum(-1)/169/3); print("  unseen drapes, 10 s from the first frame: error px at 1s %.2f 3s %.2f 10s %.2f  biggest value %.1f"%(e[:,13].mean(),e[:,43].mean(),e[:,-1].mean(),np.abs(o).max()))
np.savez('/tmp/net.npz',**{k:np.array(v) for k,v in p.items()},sg=sg,r=np.array(r),K=K)
