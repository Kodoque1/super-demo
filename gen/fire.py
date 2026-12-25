# fire: the colour of every age of a flame; a polished ball on a swing. the flow, and the light that the fire throws on the ball, are computed on the console
from lib import *; from scipy.interpolate import PchipInterpolator as PI
BGC=np.array([10,9,15.]); N=128
K=[(0,(255,252,214)),(5,(255,230,128)),(11,(255,176,50)),(18,(240,100,20)),(24,(176,42,16)),(28.5,(100,31,24)),(32,(72,50,50)),(38,(92,83,90)),(47,(76,73,88)),(55,(46,45,60)),(61,(22,21,31)),(64,tuple(BGC)),(127,tuple(BGC))]
ramp=np.stack([PI([k for k,_ in K],[c[i] for _,c in K])(np.arange(N)) for i in range(3)],-1)
Z=256/108.; R=28.; RD=R/Z           # screen dots per dot of the picture; radius of the ball on screen and in the picture
def path():      # a pendulum: deepest in the middle of the flames
    t=np.arange(330)/60.; x=64+27*np.cos(2*np.pi*t/3.1+.25); y=47-9*((x-64)/27)**2; return x,y
def dw(f,nm,a): f.write(nm+":\n"+"".join(" dw "+",".join("$%04x"%(int(v)&65535) for v in a[i:i+32])+"\n" for i in range(0,len(a),32)))
if __name__=="__main__":
    open(OUT+"fire_r.bin","wb").write(words(np.tile(to15(ramp),3)))
    # spin that a hot column gives the air, how old the flame is at its foot, how it flickers
    gx=(np.arange(18)-1)*8.; jet=1100*np.exp(-((gx-60)/26.)**2); src=(-np.gradient(jet)*.5*.5)[1:17]; c=np.arange(48); pr=np.minimum(23*np.abs((c-23.5)/24)**2.4*1.6,45); pr=(pr[::2]+pr[1::2])/2; q=np.arange(64); nt=(np.sin(2*np.pi*q*2/64)*.5+np.sin(2*np.pi*q*5/64+1)*.5)*7.5+7.5
    open(OUT+"fire_s.bin","wb").write(b"".join(np.round(a).astype('<i2').tobytes() for a in(src,pr,nt))+b"\0"*64)
    import fire_ball as FB; tiles,pal,extra=FB.build()
    open(OUT+"fire_obj.bin","wb").write(b"".join(planar(t,4) for t in tiles[0])); T=tiles[1]
    P=np.zeros(256,int); P[0]=to15(BGC); P[1:128]=to15(BGC); P[128:]=pal; P[129]=0x7fff; P[130]=0x5ef7; P[131]=0; open(OUT+"fire_pal.bin","wb").write(words(P)); v=int(to15(BGC)); open(OUT+"fire_g.bin","wb").write(bytes([100,0,0,v&255,v>>8,1,0,0,v&255,v>>8,0]))
    x,y=path()
    with open(OUT+"fire_ball.asm","w") as f:
        dw(f,"FireP",[v for a,b in zip(x,y) for v in(round(a*256),round(b*256),(round(128+(a-64)*Z-32)&255)|((round(128+(b-44)*Z-32)&255)<<8),0)])
        f.write("FireT:\n"+"".join(f" db {8*c},{8*r},{64+i},{0x10|p<<1}\n" for i,(r,c,p) in enumerate(T))); f.write(extra)
    open(OUT+"fire_def.inc","w").write(f"!FTN = {len(T)}\n"+FB.defs())
