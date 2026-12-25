# the liquid of the wine scene in the console's own arithmetic (wine_sim.c), its bowl, the hand that swirls the glass
import numpy as np,ctypes,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__)); so="/tmp/wine_sim.so"; subprocess.check_call(["gcc","-O2","-shared","-fPIC","-Wl,-Bsymbolic",HERE+"/wine_sim.c","-o",so]); L=ctypes.CDLL(so); ci=ctypes.c_int
YM,YT,YB,HW,CX=48.,17.,81.,42.,64.; N=11; EVERY=5.5; SPP=2; PRE=176; FR_=350; G_=1650/4.; DT=EVERY/60./SPP; LEVEL=-3.
arr=lambda n:np.ctypeslib.as_array((ci*(N*N)).in_dll(L,n)).reshape(N,N)
rad=lambda y:np.where(y>YM,HW*np.sqrt(np.clip(1-(np.maximum(y-YM,0)/(YB-YM))**2.3,0,1)),HW*(1-.20*((YM-y)/(YM-YT))**2))
floor_=lambda r:YM+(YB-YM)*(1-np.minimum(r/HW,.9999)**2)**(1/2.3)
g=(np.arange(N)-N//2)*8.; GX,GZ=np.meshgrid(g,g); RR=np.hypot(GX,GZ); INS=RR<HW-.5; FLO=np.round((YM-floor_(RR))*16).astype(int)*2
K1=G_*DT*DT/64/16; T1=int(round(1/K1)); UM=int(round(.25/K1)); SCALE=DT*DT/8/K1
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def hand():     # 60 a second, from PRE frames before the scene: rounds of a swirl, then a stop and two hard swings. place across, place in depth, tilt
    n=PRE+FR_; t=np.arange(n)/60.; T0=3.0+PRE/60.; om=4.2; ph=np.cumsum(np.interp(t,[0,.3,.9],[om*.7,om*.85,om])/60); amp=6*ss(t/.6)*(1-ss((t-T0+.1)/.35)); X=amp*np.sin(ph); Z=amp*np.cos(ph); m=np.zeros((n,2)); x=v=a=w=0.; q=.75
    for i in range(n):
        s=t[i]-T0; k=int(s/.45) if s>=0 else -1; bx,ba=[(-14*q,.30*q),(15*q,-.36*q),(-6*q,.10*q),(0,0)][min(k,3)] if k>=0 else (0,0); v+=(bx*1.2-x)*.047-v*.2; x+=v; w+=(ba*1.1-a)*.041-w*.19; a+=w; m[i]=x,a
    k=np.ones(7)/7; f=lambda u:np.convolve(np.pad(u,3,mode='edge'),k,'valid'); return f(X+m[:,0]),f(Z),f(m[:,1])
def forces():   # two numbers per step
    X,Z,a=hand(); d2=lambda q:np.gradient(np.gradient(q)*60)*60; ax,az=d2(X),d2(Z); o=[]
    for p in range(int(len(X)/EVERY)-1):
        for s in range(SPP): f=int((p*SPP+s)*EVERY/SPP); q=slice(f,f+2); o.append((2*int(round((-ax[q]*np.cos(a[q])+G_*np.sin(a[q])).mean()*SCALE)),2*int(round(-az[q].mean()*SCALE))))
    return o
def setup():
    ci.in_dll(L,'T1').value=T1; ci.in_dll(L,'UM').value=UM; arr('b')[:]=FLO; arr('in')[:]=INS; arr('h')[:]=np.where(INS,np.clip(int(LEVEL*16)*2-FLO,0,None),0); arr('U')[:]=0; arr('W')[:]=0
state=lambda:{k:arr(k).copy() for k in('h','U','W')}
def run():      # -> forces from the start of the scene, states: before the first step, then after every picture's steps
    setup(); F=forces(); p0=int(PRE/EVERY)*SPP
    for f in F[:p0]: L.step(*f)
    o=[state()]; F=F[p0:]
    for i,f in enumerate(F):
        L.step(*f)
        if i%SPP==SPP-1: o.append(state())
    return F,o
if __name__=="__main__":
    F,o=run(); print('unit',T1,'limit',UM,'columns',INS.sum(),'steps',len(F),'forces',np.abs(F).max(0),'wine',o[0]['h'].sum(),o[-1]['h'].sum(),'deepest',max(s['h'].max() for s in o),'least',min(s['h'].min() for s in o),'levels',[(min((s['h']+FLO)[INS].min() for s in o)),max((s['h']+FLO)[INS].max() for s in o)])
