# compare the console's picture with a full ray trace of the same instant: how many reflected-floor pixels land on the right colour of square?
import sys,subprocess,re,glob,os; sys.path.insert(0,os.path.abspath('gen')); os.chdir('gen'); 
import balls as G; from trace import *; import cv2; os.chdir('..')
D=dict(re.findall(r"!(\w+) = (-?\d+)",open('build/balls_def.inc').read()))
def run(core,start,frames):
    subprocess.run(["./build.sh","asm"],env=dict(os.environ,START=str(start)),capture_output=True); [os.remove(f) for f in glob.glob('/tmp/c_*')]
    o=subprocess.run(["tools/run",core,"impossible.sfc",str(frames[-1]+2),"-s",",".join(map(str,[f+1 for f in frames])),"-p","/tmp/c_","-m","0:160"],capture_output=True,text=True).stdout
    return {int(l.split(":")[0]):[int(x,16) for x in l.split(":")[1].split()] for l in o.split("\n") if re.match(r"^\d+: ",l)}
core="tools/bsnes-libretro/bsnes_libretro.so"; w=lambda r,a:r[a]|r[a+1]<<8; tot=[0,0]
for start,ks in((0,[0]),(1,[1,2,3]),(11,[4])):
    fr=list(range(60,150,11)); M=run(core,start,fr); P=np.load("/tmp/balls_pal.npy")
    for k in ks:
        b=G.SH[k]; good=n=0; hit0,floor,idx=G.static(b)
        for f in fr:
            r=M[f]; im=cv2.imread(f"/tmp/c_{f+1:05d}.ppm"); im=im[(im.shape[0]-224)//2:][:224,:,::-1].astype(int); hi=(w(r,0x70+2*(k-1))&63) if start==1 else 0
            cy=b["H"][0]+(b["H"][-1]-b["H"][0])*hi/63; x0,y0=G.geom(b,cy); s=b["s"]; h2,fl,u,v,Dd,rr,nn,sh=ball(b["x"],cy,b["z"],b["R"],x0,y0,s,s,b.get("kind","chrome"))
            # floor lines of the real camera position (the console keeps 1/16 texel)
            cx,cz=w(r,0x60)/512.,w(r,0x62)/512.; par=(np.floor(u+b["x"]+cx)+np.floor(v+b["z"]+cz)).astype(int)&1; frc=lambda a:np.abs(a-np.round(a)); g=lambda a:np.abs(np.gradient(a)[0])+np.abs(np.gradient(a)[1])
            edge=(frc(u+b["x"]+cx)<g(np.where(fl,u,0))*.7+.04)|(frc(v+b["z"]+cz)<g(np.where(fl,v,0))*.7+.04); m=floor&fl&h2&~sh&~edge; Y,X=np.mgrid[y0:y0+s,x0:x0+s]; m&=(Y<205)&(Y>34)
            lum=im[np.clip(Y,0,223),X].sum(-1); cl=np.where(idx>=12,1,0); ok=0
            for c in(0,1):
                q=m&(cl==c)
                if q.sum()>20: th=(lum[q].max()+lum[q].min())/2; good+=((lum>th)[q]==(par[q]>0)).sum(); n+=q.sum()
        print(f"{b['n']:6} {n:6} floor pixels compared, {100*good/n:.1f} % on the right square"); tot[0]+=good; tot[1]+=n
print(f"all    {100*tot[0]/tot[1]:.1f} %")
