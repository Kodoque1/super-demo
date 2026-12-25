# the splash (what a duck drops into the echo buffer) and the 8 taps that move it
from pondsim import wavelet
q=list(map(int,open('taps.txt').read().split()))   # from fir.py
w=wavelet(27000,22,.40,7.5); w-=int(w.mean()); w&=~1
hi=[int(round(v/256)) for v in w]; e=sum(hi); k=len(hi)-1
while e: hi[k%64]-=1 if e>0 else -1; e=sum(hi); k-=3        # no net water added
for n,o in(("injl",1),("injr",3)):
    open("../build/%s.inc"%n,"w").write("".join(f" mov a,!ECHO+{i*4+o}\n clrc\n adc a,#${v&255:02x}\n mov !ECHO+{i*4+o},a\n" for i,v in enumerate(hi) if v))
print("splash cells",sum(v!=0 for v in hi),"peak",max(hi),min(hi)); open("../build/splash.txt","w").write(" ".join(map(str,hi)))
# the chip applies tap 0 to the OLDEST sample, hence the reversal; negated because the feedback is -1
open("../build/water.inc","w").write("fir: db "+",".join(str((-v)&255) for v in q[::-1])+"\n")
