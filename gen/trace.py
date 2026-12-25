# the ray tracer behind the chrome-ball tables. world: 1 unit = 1 floor square, floor y=0, camera at (0,HC,0) looking along +z
import numpy as np, math
F,HC,HZ=210.,1.7,88.                         # focal length in pixels, camera height, horizon line
SUN=np.array([-.42,.90,.10]); SUN/=np.linalg.norm(SUN)
def shade_rays(o,d):                          # where a ray ends: (is_floor, u, v, distance or elevation)
    fl=d[...,1]<-1e-4; t=np.where(fl,-o[...,1]/np.minimum(d[...,1],-1e-4),0); return fl,o[...,0]+t*d[...,0],o[...,2]+t*d[...,2],np.where(fl,t,d[...,1])
def ball(cx,cy,cz,R,x0,y0,w,h,kind="chrome"): # pixels (x0..x0+w, y0..y0+h) of a mirror ball: hit mask, floor mask, u, v (relative to the ball centre), dist, reflected dir
    X,Y=np.meshgrid(x0+np.arange(w)+.5,y0+np.arange(h)+.5); d=np.stack([(X-128)/F,-(Y-HZ)/F,np.ones_like(X)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    o=np.array([0,HC,0.]); c=np.array([cx,cy,cz]); oc=o-c; b=(d*oc).sum(-1); q=b*b-(oc@oc-R*R); hit=q>0; t=-b-np.sqrt(np.maximum(q,0)); p=o+t[...,None]*d; n=(p-c)/R
    if kind=="chrome": r=d-2*(d*n).sum(-1,keepdims=True)*n; e=p
    else:
        def refr(i,n,eta): k=1-eta*eta*(1-(i*n).sum(-1,keepdims=True)**2); return eta*i-(eta*(i*n).sum(-1,keepdims=True)+np.sqrt(np.maximum(k,0)))*n
        i=refr(d,n,1/1.45); s=-2*((p-c)*i).sum(-1,keepdims=True); e=p+s*i; m=(e-c)/R; r=refr(i,-m,1.45); r/=np.linalg.norm(r,axis=-1,keepdims=True)
    fl,u,v,D=shade_rays(e,r); sh=fl&(np.linalg.norm(np.cross(np.stack([u,0*u,v],-1)-c,SUN),axis=-1)<R*.98)   # its own shadow on the floor
    return hit,fl,u-cx,v-cz,D,r,n,sh
