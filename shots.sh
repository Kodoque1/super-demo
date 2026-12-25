#!/bin/sh
# shots.sh scene n step out : start at a scene, take n frames every step
START=$1 ./build.sh asm > /tmp/build.log 2>&1; grep -E "error" /tmp/build.log | grep -v assume && { grep -E 'error' /tmp/build.log | head -8; exit 1; }
L=$(python3 -c "print(','.join(str(${5:-52}+i*$3) for i in range($2)))"); rm -f /tmp/a_*
tools/run ${CORE:-tools/snes9x/libretro/snes9x_libretro.so} impossible.sfc $((${5:-52}+$2*$3+2)) -p /tmp/a_ -s $L -m 0:1232 ${IN:+-i $IN} 2>/dev/null > /tmp/mem.txt
python3 - $4 <<'P'
import cv2,glob,numpy as np,sys,re
im=[cv2.imread(x) for x in sorted(glob.glob('/tmp/a_*.ppm'))]; n=4
while len(im)%n: im.append(im[-1]*0)
cv2.imwrite(sys.argv[1]+'.png',cv2.resize(np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_NEAREST if 0 else cv2.INTER_AREA))
R=[[int(x,16) for x in l.split(":")[1].split()] for l in open('/tmp/mem.txt') if re.match(r"^\d+: ",l)]
w=lambda r,a:r[a]|r[a+1]<<8
fr=np.array([w(r,2) for r in R]); s0=max(1,int(np.where(fr==1)[0][-1])) if (fr==1).any() else 1; d=np.diff(fr[s0:]); c=np.array([w(r,0x50) for r in R[s0+6:]]); c=np.where(c<225,c+37,c-225)
u=np.array([w(r,0x4c4) for r in R[s0+6:]]); print("upload ends at line",u.max(),"mean",int(u.mean()),end=" | ")
print("scene",R[-1][0x10],"st",w(R[-1],4),"frames",len(fr)-s0,"dropped",int((d==0).sum()),"lines max",c.max(),"mean",int(c.mean()))
P
