# all samples are synthesised here, tuned so pitch $1000 = 500 Hz fundamental (64-sample period at 32 kHz)
import numpy as np
OUT="../build/"; sr=32000; rng=np.random.default_rng(4)
F=[(0,0),(15/16,0),(61/32,-15/16),(115/64,-13/16)]
def brr(x,loop=None):   # x int16 array, len multiple of 16; loop start sample
    x=np.clip(np.round(x),-32000,32000).astype(int); out=bytearray(); p1=p2=0; lb=None if loop is None else loop//16; n=len(x)//16
    for b in range(n):
        s=x[b*16:b*16+16]; best=None
        fl=[0] if b==0 or b==lb else ([0,1,2,3])
        for f in fl:
            a,c=F[f]
            for sh in range(1,13):
                q1,q2=p1,p2; err=0; nib=[]
                for v in s:
                    pr=a*q1+c*q2; d=int(round((v/2-pr)*2/(1<<sh))) ; d=max(-8,min(7,d)); r=int(((d<<sh)>>1)+pr); r=max(-32768,min(32767,r)); r=((r*2+32768)&65535)-32768; r=r//2
                    nib.append(d&15); err+=(v/2-r)**2; q2,q1=q1,r
                    if best and err>best[0]: break
                else:
                    if best is None or err<best[0]: best=(err,f,sh,nib,q1,q2)
        _,f,sh,nib,p1,p2=best; end=b==n-1
        out.append(sh<<4|f<<2|((2 if loop is not None else 0) if end else 0)|(1 if end else 0))
        for i in range(0,16,2): out.append(nib[i]<<4|nib[i+1])
    return bytes(out)
def cyc(h,n=64): t=np.arange(n)/64; return sum(a*np.sin(2*np.pi*k*t+p) for k,a,p in h)
def norm(x,a=26000): return x/np.abs(x).max()*a
S={}
# music box: bell attack settling on a pure loop
n=1024; t=np.arange(n+64)/64; e=np.exp(-t/3.2); e2=np.exp(-t/1.2)
x=np.sin(2*np.pi*t)+.28*np.sin(4*np.pi*t)+e*.42*np.sin(2*np.pi*4*t)+e2*.4*np.sin(2*np.pi*7*t)+e2*.18*np.sin(2*np.pi*11*t); S["box"]=(norm(x),n)
# marimba-like pluck
n=512; t=np.arange(n+64)/64; e=np.exp(-t/1.6); x=np.sin(2*np.pi*t)+.10*np.sin(4*np.pi*t)+e*.5*np.sin(2*np.pi*4*t+.3)+np.exp(-t*3)*.35*rng.normal(size=n+64); S["pluck"]=(norm(x),n)
# round bass
x=cyc([(1,1,0),(2,.45,.4),(3,.20,.9),(4,.08,0),(5,.04,1)]); S["bass"]=(norm(x),0)
# drums
n=2400; t=np.arange(n)/sr; f=48+150*np.exp(-t*55); S["kick"]=(norm(np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*26),30000),None)
n=1120; t=np.arange(n)/sr; w=np.diff(rng.normal(size=n+1)); S["shake"]=(norm(w*np.exp(-t*110)*np.minimum(1,t*600),15000),None)
# slime voices: additive glottal source through vowel formants, 5.5 Hz vibrato baked into the loop
def vowel(fm,breath=.0):
    P=91; n=64*P; t=np.arange(n)/n; ph=2*np.pi*(P*t+.55*np.sin(2*np.pi*t)/(2*np.pi)*1.6); x=np.zeros(n)
    for k in range(1,24):
        f=k*500*.62; g=sum(a/(1+((f-c)/b)**2) for c,b,a in fm)*(1/k**.55); x+=g*np.sin(k*ph+k*k*.35)
    x*=1+.10*np.sin(2*np.pi*t+1); return norm(x,24000)
S["voA"]=(vowel([(760,140,1),(1250,180,.6),(2700,300,.18)]),0)
S["voO"]=(vowel([(420,130,1),(760,150,.55),(2400,300,.06)]),0)
S["voE"]=(vowel([(380,120,.9),(2050,260,.45),(2900,300,.2)]),0)
# water plop: rising bubble
n=4000; t=np.arange(n)/sr; f=330+900*(t/.125)**1.6; S["plop"]=(norm(np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*24)*np.minimum(1,t*500)+.12*rng.normal(size=n)*np.exp(-t*160)),None)
# quack: buzzy source, sweeping nasal formants
n=5200; t=np.arange(n)/sr; f0=330-90*(t/.16)+14*np.sin(2*np.pi*31*t); ph=2*np.pi*np.cumsum(f0)/sr; x=np.zeros(n)
for k in range(1,34):
    f=k*f0; g=1/(1+((f-1150+900*(t-.05))/230)**2)+.55/(1+((f-2350)/320)**2)+.12/(1+((f-500)/200)**2); x+=g*np.sin(k*ph)*(f<9000)
S["quack"]=(norm(x*np.minimum(1,t*260)*np.minimum(1,np.maximum(0,(.16-t)*28)),24000),None)
# ratchet click + pop
n=800; t=np.arange(n)/sr; S["click"]=(norm(np.sin(2*np.pi*1900*t)*np.exp(-t*420)+.5*np.sin(2*np.pi*740*t)*np.exp(-t*260)+.4*rng.normal(size=n)*np.exp(-t*900),22000),None)
n=1920; t=np.arange(n)/sr; f=300+2200*np.exp(-t*70)[::1]; S["pop"]=(norm(np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*60),28000),None)
# chip pulse for arpeggios, soft lead with vibrato, clap
h=[(k,abs(np.sin(np.pi*k*.25))*2/(np.pi*k)*np.exp(-k/14),0) for k in range(1,22)]; S["chip"]=(norm(cyc(h),19000),0)
P=91; n=64*P; t=np.arange(n)/n; ph=2*np.pi*(P*t+.13*np.sin(2*np.pi*t)); S["lead"]=(norm(sum(a*np.sin(k*ph) for k,a in((1,1),(2,.35),(3,.42),(4,.12),(5,.2),(7,.08))),22000),0)
n=2080; t=np.arange(n)/sr; w=np.convolve(rng.normal(size=n+8),[1,.6,-.2,-.7,-.9,-.3,.3,.4],'same')[:n]; env=sum(np.exp(-np.maximum(0,t-d)*r_)*(t>=d) for d,r_ in((0,420),(.010,420),(.021,75))); S["clap"]=(norm(w*env,20000),None)
order=["box","pluck","bass","kick","shake","voA","voO","voE","plop","quack","click","pop","chip","lead","clap"]
base=0x1900; data=bytearray(); direc=bytearray()
for nm in order:
    x,l=S[nm]; x=np.asarray(x); x=x[:len(x)//16*16]
    b=brr(x,l); a=base+len(data); lp=a+(l//16*9 if l is not None else 0); direc+=a.to_bytes(2,'little')+lp.to_bytes(2,'little'); data+=b; print(nm,len(b),end="  ")
print("\ntotal",len(data),"ends at $%04x"%(base+len(data)))
open(OUT+"smp_dir.bin","wb").write(direc); open(OUT+"smp.bin","wb").write(data)
# note -> pitch, note 0 = C0 (16.35 Hz); note 60 = C5
p=[min(0x3fff,int(round(16.3516*2**(i/12)*64/32000*4096))) for i in range(96)]
open(OUT+"pitch.bin","wb").write(b"".join(v.to_bytes(2,'little') for v in p)); print("C5=$%x"%p[60])
