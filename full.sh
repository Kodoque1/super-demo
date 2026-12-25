#!/bin/sh
# full.sh out n step first: stills from the complete demo, from power on
L=$(python3 -c "print(','.join(str($4+i*$3) for i in range($2)))"); rm -f /tmp/f_*; tools/run ${CORE:-tools/snes9x/libretro/snes9x_libretro.so} impossible.sfc $(($4+$2*$3+2)) -p /tmp/f_ -s $L 2>/dev/null >/dev/null
python3 -c "
import cv2,glob,numpy as np
im=[cv2.imread(x) for x in sorted(glob.glob('/tmp/f_*.ppm'))]; n=6
while len(im)%n: im.append(im[-1]*0)
cv2.imwrite('$1',cv2.resize(np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]),None,fx=1.1,fy=1.1,interpolation=cv2.INTER_AREA))"
