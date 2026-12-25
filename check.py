# full run on an emulator core, per scene: did the 60-a-second part ever miss a frame, how many new pictures a second does the background renderer deliver, where does the beam stand at the end of the work
import subprocess,sys,re,numpy as np
core=sys.argv[1] if len(sys.argv)>1 else "tools/snes9x/libretro/snes9x_libretro.so"; n=int(sys.argv[2]) if len(sys.argv)>2 else 2800; extra=sys.argv[3:]
out=subprocess.run(["tools/run",core,"impossible.sfc",str(n),"-m","0:1232"]+extra,capture_output=True,text=True).stdout
R=np.array([[int(x,16) for x in l.split(":")[1].split()] for l in out.split("\n") if re.match(r"^\d+: ",l)],int); w=lambda a:R[:,a]|R[:,a+1]<<8
fr,st,sl,sc,tr,cpu,up=w(2),w(4),R[:,0x1a],R[:,0x10],R[:,0x12],w(0x50),w(0x4c4); s0=int(np.where(fr==1)[0][-1]); names="hero three glass statue sea head silk run blast wine wall fire hair face".split(); cnt={4:0x78,5:0x66,6:0x78,7:0x68,8:0x62,9:0x62,10:0x62,11:0x62,12:0x62,13:0x62}
c=np.where(cpu<225,cpu+37,cpu-225); lost=0; print("frames run",len(fr)-s0,"| engine ticks",int(fr[-1]-1))
for s in range(sl.max()+1):
    k=np.where((np.arange(len(fr))>s0+4)&(sl==s)&(tr!=2))[0]
    if len(k)<8: continue
    k=k[:np.where(np.diff(k)>1)[0][0]+1] if (np.diff(k)>1).any() else k; e=sc[k[0]]; miss=len(k)-1-int(fr[k[-1]]-fr[k[0]]); 
    if e in cnt: v=w(cnt[e])[k]; g=np.where(v>0)[0]; pic="new pictures a second %.1f"%((v[-1]-v[g[0]])/(len(v)-1-g[0])*60.1) if len(g)>1 else ""
    else: pic="60 a second, work ends at line %d of 262, uploads at %d"%(c[k].max(),up[k].max())
    lost+=max(0,miss-1 if e in cnt else miss); print(f"{s:2} {names[e]:7} frames {len(k):4}  missed {max(0,miss-1 if e in cnt else miss)}  {pic}")
print("missed in all:",lost)
