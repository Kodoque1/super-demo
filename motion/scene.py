import numpy as np,ctypes,sys,subprocess
subprocess.run('gcc -O3 -march=native -fopenmp -shared -fPIC -Wl,-Bsymbolic ../gen/man_sim.c -o man_sim.so -lm',shell=True,check=True); L=ctypes.CDLL('./man_sim.so'); L.init(); P=lambda a:a.ctypes.data_as(ctypes.c_void_p); R=np.load('../gen/man_ref.npz')['R'].astype(np.float32).copy(); TN=len(R); STEPS=144; AJ=[0,1,2,3,4,5,7,9]
def ctl(fn):      # controller in console numbers: K bytes, wanted angles with the fixed part added
    q=np.load(fn,allow_pickle=True); KU=10430.378/32/4; KI=np.clip(np.round(q['K']*KU),-127,127).astype(np.int32); TG=np.zeros((TN,11),np.int16); o=np.zeros(19,np.int16)
    for t in range(TN-1): L.refint(P(R[t+1].copy()),P(o),ctypes.c_void_p(TG[t].ctypes.data))
    TG[:,AJ]=(TG[:,AJ].astype(int)+np.round(q['k']*10430.378).astype(int)+32768)%65536-32768; return KI.reshape(-1,19).copy(),TG.copy()
def play(c,thr,steps=STEPS,stop=0,want=True):
    t=np.array(thr,np.int32).reshape(-1,6).copy(); out=np.zeros((steps*2,40),np.int16); lt=L.film(P(R),TN,P(c[0]),P(c[1]),steps,P(t),len(t),P(out) if want else None,stop,None); return lt,out
