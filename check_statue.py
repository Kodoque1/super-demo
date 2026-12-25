# the statue on the console against the path tracer itself (not its 236-answer summary): it starts the ROM there
import subprocess,re,sys,cv2,glob,os,numpy as np
sys.path.insert(0,os.path.abspath("gen")); os.chdir("gen"); from lib import *; import statue as S; os.chdir("..")
core=sys.argv[1] if len(sys.argv)>1 else "tools/snes9x/libretro/snes9x_libretro.so"; subprocess.run("START=2 ./build.sh asm >/tmp/b.log 2>&1",shell=True); fs=list(range(70,320,7)); [os.remove(f) for f in glob.glob("/tmp/q_*")]
out=subprocess.run(["tools/run",core,"impossible.sfc","330","-p","/tmp/q_","-s",",".join(map(str,fs)),"-m","0:128"],capture_output=True,text=True).stdout
M={int(l.split(":")[0]):[int(x,16) for x in l.split(":")[1].split()] for l in out.split("\n") if re.match(r"^\d+: ",l)}; R=dict((n,(m,b)) for n,m,b in S.RAMP); L=list(S.RAMP); e1=[]; 
for f in fs:
    m=M[f-1]                            # the picture shown is the one worked out the frame before
    if m[0x10]!=3 or m[0x12]: continue
    st=m[4]|m[5]<<8; im=cv2.imread(f"/tmp/q_{f:05d}.ppm")[...,::-1].astype(float)/255; ref=np.zeros((224,256,3))
    for a,c,s in ((m[0x61],m[0x6c],m[0x6a]),(m[0x63],m[0x6e],m[0x6b])):
        if c==m[0x6e] and st<96: continue
        t=S.D[:,:,a&127][...,None]*(s+3)/10; g=np.array([1,1.1,1.3]) if c==0 else 1.; n,mx,b=L[c]; ref+=np.maximum(np.array(mx)/31*t**g,np.array(b)/31*(1-t))
    k=np.ones((224,256),bool); k[205:]=0; bl=lambda x:cv2.GaussianBlur(x,(0,0),1.2)
    d=np.abs(bl(im)-bl(ref)).max(-1); lx=[]
    for a in(m[0x61]&127,m[0x63]&127):
        x,y=S.px[a],S.py[a]; k[max(0,y):max(0,y+32),max(0,x):max(0,x+32)]=0
    e1.append((f,d[k].mean(),np.percentile(d[k],99)))
e=np.array(e1); print(len(e),"frames compared | mean difference %.1f %% of full brightness, 99th percentile %.1f %%, worst frame mean %.1f %%"%(e[:,1].mean()*100,e[:,2].mean()*100,e[:,1].max()*100))
