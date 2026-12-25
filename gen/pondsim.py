import numpy as np, cv2, sys
def dsp_pass(x,q):   # exact S-DSP: 15-bit history, >>6 per tap, EFB=-128 on negated taps
    N=len(x); s=np.zeros(N,int); h=x>>1
    for i in range(8): s+=(np.roll(h,7-i if 0 else i)*(-int(q[i])))>>6
    s=np.clip(s,-32768,32767)&~1
    return np.clip((s*-128)>>7,-32768,32767)&~1
def wavelet(amp,s0,k0,w):
    n=np.arange(64); return (amp*np.exp(-((n-s0)/w)**2)*np.cos(k0*(n-s0))).astype(int)
def run(q,T,drops,src):
    x=np.zeros(512,int); out=[]
    for t in range(T):
        out.append(x.copy())
        x=dsp_pass(x,q); x[488:512]=0
        if t in drops: x[:64]=np.clip(x[:64]+src,-32768,32767)
    return np.array(out)
if __name__=="__main__":
    W,H=256,224; yy,xx=np.mgrid[:H,:W]
    qs={"c1.2":[-16,55,55,23,22,-4,-23,15],"c1.5":[-33,57,49,32,23,4,-19,14],"c1.8":[-41,47,50,32,28,9,-9,11]}
    rows=[]
    for n,q in qs.items():
        src=wavelet(24000,26,.24,9); src-=int(src.mean())
        A=run(q,200,{0,70},src); im=[]
        for t in(12,35,70,110,150):
            r=np.hypot(xx+.5-80,(yy+.5-136)*1.9); l=np.minimum((r/2.5).astype(int),96)
            v=np.r_[A[t][2:482:5][:96],0]; g=np.r_[5.5/np.sqrt(np.arange(96)+4)*np.clip((96-np.arange(96))/12,0,1),0]
            h=np.clip(v*g/9000,-1,1)[l]
            c=np.where(h[...,None]>0,np.array([70,150,190.])+(np.array([235,255,250.])-[70,150,190.])*h[...,None],np.array([70,150,190.])+(np.array([70,150,190.])-[20,70,125.])*h[...,None])
            im.append((np.round(c/255*31)*255/31).astype(np.uint8))
        rows.append(np.hstack(im)); print(n,[int(np.abs(A[t]).max()) for t in(1,12,35,70,110,150)])
    cv2.imwrite("/tmp/p.png",np.vstack(rows)[:,:,::-1])
