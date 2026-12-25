# the hair scene: how the head moves, where every lock grows, the numbers the console looks up. the hair itself is moved by hair_sim.c in the console's own arithmetic
import numpy as np,ctypes,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__)); so="/tmp/hair_sim.so"; subprocess.check_call(["gcc","-O2","-shared","-fPIC",HERE+"/hair_sim.c","-o",so]); J=ctypes.CDLL(so); ci=ctypes.c_int; A=lambda n,*s:np.ctypeslib.as_array((ci*int(np.prod(s))).in_dll(J,n)).reshape(s); IP=lambda a:np.ascontiguousarray(a,np.int32).ctypes.data_as(ctypes.c_void_p); B8=lambda a:a.ctypes.data_as(ctypes.c_void_p)
NG,NN,NL=18,5,25; EVERY=6; FPS=60/EVERY; NPIC=int(288/EVERY)+4; W,H=128,88; S_=1.92; CY0=-.2; PIV=np.array([0,-9.,-1.5]); KEY=np.array([-.7134660,.4954625,.4954625]); RIM=np.array([.9173649,.2548236,-.3057883]); OFFS=20
nm=lambda v:np.array(v,float)/np.linalg.norm(v); ev=lambda v:2*np.round(np.asarray(v,float)*16).astype(int)
def rot(y,p,r=0):
    c,s=np.cos(y),np.sin(y); a=np.array([[c,0,s],[0,1,0],[-s,0,c]]); c,s=np.cos(p),np.sin(p); b=np.array([[1,0,0],[0,c,-s],[0,s,c]]); c,s=np.cos(r),np.sin(r); return np.array([[c,-s,0],[s,c,0],[0,0,1]])@b@a
#      time, body, head yaw, nod, tilt, dx, dy: a turn of one and a quarter, a bow, the head thrown back, a look at the camera
KEYS=np.array([(0,-6.9,0,.0,0,0,0),(.10,-6.8,0,.0,0,0,0),(1.62,1.05,.12,-.05,0,0,0),(1.80,1.32,-.05,.0,0,0,0),(2.35,1.45,0,.10,0,-4,0),(2.70,1.45,0,1.05,0,3,-2),(2.86,1.45,0,1.10,0,4,-3),(3.12,1.45,0,-.66,0,-8,2),(3.40,1.42,0,-.40,0,-6,1),(3.85,.75,-.35,-.05,.05,0,0),(4.2,.60,-.30,.0,.08,0,0),(4.8,.55,-.28,.0,.08,0,0),(9.,.55,-.28,.0,.08,0,0)])
def pose_at(t):
    k=KEYS; i=int(np.clip(np.searchsorted(k[:,0],t,'right')-1,0,len(k)-2)); a,b=k[i],k[i+1]; s=np.clip((t-a[0])/(b[0]-a[0]),0,1); s=s*s*(3-2*s) if i!=1 else 1.18*s-.18*s*s*s; return a[1:]*(1-s)+b[1:]*s
TS=np.arange(NPIC)/FPS
def key(t):       # the pictures of the head come in steps of .08 radians
    q=pose_at(t)[:4]; q=np.r_[(q[0]+np.pi)%(2*np.pi)-np.pi,q[1:]]; return tuple(int(v) for v in np.round(q/.08))
# ---- where the locks grow: thirteen around the back and the sides, five further up and in front
rg=np.random.default_rng(1); hc=np.array([0,4.2,-1.2])*S_; hr=np.array([8.1,9.6,9.6])*S_; R0=[];T_=[];L_=[]
for pol,n,ln in ((94,13,10.5),(66,5,11.)):
    th=np.radians(np.linspace(66,294,n) if n>8 else np.r_[np.linspace(52,76,n//2),np.linspace(285,309,n-n//2)]); po=np.radians(pol+rg.uniform(-9,9,n))
    for t,q in zip(th,po):
        d=np.array([np.sin(q)*np.sin(t),np.cos(q),np.sin(q)*np.cos(t)]); o=nm([d[0],0,d[2]]); R0.append(hc+d*hr-PIV*S_); L_.append(ln*rg.uniform(.92,1.08)); T_.append([nm(v) for v in [o*.14+[0,-1,0]]+[o*(.14-.10*i)+np.array([0,-1,0])+rg.normal(size=3)*.06 for i in range(2)]])
R0=np.array(R0);T_=np.array(T_);L_=np.array(L_); LCL=np.quantile(L_,[.12,.38,.62,.88]); LCI=np.abs(L_[:,None]-LCL).argmin(1)
GA=np.r_[np.arange(NG),[0,1,2,10,11,13,16]]; GB=np.r_[np.arange(NG),[1,2,3,11,12,14,17]]                       # seven locks lie half way between two others
HSP=hc-PIV*S_; SCS=np.array([[0,-13.,-1.],[4.5,-19.2,-1],[-4.5,-19.2,-1]])*S_; RAD=[8.6*S_*.96,3.6*S_,4.6*S_]
W0=np.array([7.,9.4,9.8,8.6,6.2,3.])
def pic(t):       # numbers of one picture: roots and directions of growth, the balls hair cannot enter (head, neck, shoulders), shift of the head's picture
    q=pose_at(t); B=rot(q[0],0); M=B@rot(*q[1:4]); mv=np.array([q[4],q[5],0]); c=PIV*S_+mv; L=LCL[LCI][:,None]; fl=np.array([1,-1,1]); r=(R0@M.T+c)*fl; T=T_@M.T*fl
    return ev(np.concatenate([r,L*(.9*T[:,0]+.5*T[:,1]),L*.16*T[:,2]],1)).ravel(),ev(np.r_[(M@HSP+c)*fl,(((SCS-PIV*S_)@B.T+PIV*S_+mv)*fl).ravel()]),int(round(mv[0])),int(round(-mv[1]))+7        # seven rows further down: the picture of the shoulders ends below the frame
def tables():
    u=(np.arange(4096)-2048)*2/32.; A('SQ',4096)[:]=np.minimum(np.round(u*u*16),1024*16); A('DRG',4096)[:]=2*np.round((np.arange(4096)-2048)*(.97**(15/FPS))).astype(int); A('F',6144)[:]=2*np.round((np.arange(6144)-3072.)**2/1024).astype(int)
    q=np.r_[(np.arange(512)+.5)*8,(np.arange(512)+.5)*128]/16.
    for t,r in enumerate(list(LCL)+RAD): A('MT',7,1024)[t]=2*np.minimum(np.round(256*r/np.sqrt(q)),1000)
    for t,r in enumerate(RAD): A('RB',4)[t]=int(r*32); A('R2',4)[t]=int(r**2*16)
    ci.in_dll(J,'GRAV').value=2*int(round(2.*(15/FPS)**2*16)); ci.in_dll(J,'BELOW').value=int(13.5*32); A('LC',NG)[:]=LCI
    t=(np.arange(2048)-1024)*2/32.; A('TB',2048)[:]=np.clip(np.floor((t/23.+1)*16),0,31); V=np.array([0,0,1.]); KL,KH,RH=nm(KEY),nm(KEY+V),nm(RIM+V*.6); g=(np.arange(32)+.5)/16-1; Y,X=np.meshgrid(-g,g,indexing='ij')
    for s in range(2): Z=np.sqrt(np.clip(1-X*X-Y*Y,0,1))*(1-2*s); T=np.stack([X,Y,Z],-1); T/=np.linalg.norm(T,axis=-1,keepdims=True); f=lambda k:np.clip(1-(T@k)**2,0,1); A('LM',2,1024)[s]=np.round(23*np.sqrt(f(KL))+19*f(KH)**60+12*f(RH)**40).astype(int).ravel()
    z=(np.arange(256)*16-2048)/32.; A('ZK',256)[:]=np.round(np.clip((z-6)*.45,-16,0)); A('LOGT',1024)[:]=np.round(np.log2(np.maximum(np.arange(1024),1))*100).astype(int); A('EXPT',1024)[:]=np.minimum(np.round(256*2.**((np.arange(1024)-1023)/100.)),256); A('NODE',8)[:6]=np.round(np.arange(6)*1.2+2)
    for i in range(NN):
        for r in range(2):
            for s in range(16): sec=np.sqrt(1+(min(s,8)/8.)**2); a=W0[i]*.75+W0[i+1]*.25; b=W0[i]*.25+W0[i+1]*.75; A('WD',NN,2,16)[i,r,s]=int(np.clip(round((b if r else a)*sec),2,18))
    for n in range(1,25):
        for d in range(-64,64): nA=(n+1)//2; nB=n-nA; k=int(np.trunc(d/n)); A('KA',25,128)[n,d+64]=k; A('KB',25,128)[n,d+64]=int(np.round((d-k*nA)/nB)) if nB else 0
    ns=np.random.default_rng(4).uniform(-1,1,256); P=A('PT',2,4,20,20); P[:]=0
    for c in range(2):
        for v in range(4):
            for wd in range(1,20):
                for j in range(wd): x=(j+.5)/wd*2-1; P[c,v,wd,j]=int(np.round(-9.5*x**4-(5. if c else 4.)*x+6*ns[v*64+(j*2+v*7+wd)%64]))
    A('ga',NL)[:]=GA; A('gb',NL)[:]=GB
def ramp():       # one ramp of 64 hair colours, dark to glint
    k=np.linspace(0,1,64); st=[(0,(.004,.0015,.0015)),(.18,(.020,.007,.004)),(.40,(.085,.030,.012)),(.60,(.24,.095,.035)),(.78,(.56,.29,.12)),(.90,(.95,.66,.38)),(1.,(1.7,1.45,1.15))]; return np.stack([np.interp(k,[s for s,_ in st],[v[i] for _,v in st]) for i in range(3)],1)
tone=lambda c:(1-np.exp(-np.clip(c,0,None)*1.875))**(1/2.2)*255
def start(first=41):   # hair at rest around the first pose
    a,s,*_=pic(TS[0])
    for i in range(first): J.step(IP(a),IP(s),int(i==0))
