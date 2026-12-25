# blocks and a wrecking ball: tables for corners at every angle, contact forces by distance, a few sprites. the physics is all on the console
from lib import *; from statue_hue import hue15
a=np.arange(256)*2*np.pi/256; c,s=np.cos(a),np.sin(a); HX,HY,E=7.,4.5,2.9; R=4.6; RB=8.
def ftab(R2,n,k): 
    F=np.zeros((n,n))
    for i in range(n):
        for j in range(n): x,y=(i+.5)/2,(j+.5)/2; d=math.hypot(x,y); F[i,j]=k*max(0,R2-d)*x/d*256
    return F
def tone(c): return (1-np.exp(-np.asarray(c)*1.5))**(1/1.8)
if __name__=="__main__":
    with open(OUT+"wall_dat.inc","w") as f:
        dw=lambda n,v:f.write(f"{n}: dw "+",".join(str(int(round(float(q)))&65535) for q in np.asarray(v).ravel())+"\n")
        dw("WaAx",(HX*c-(-HY)*s)*256); dw("WaAy",(HX*s+(-HY)*c)*256); dw("WaBx",(HX*c-HY*s)*256); dw("WaBy",(HX*s+HY*c)*256); dw("WaEx",E*c*256); dw("WaEy",E*s*256); dw("WaF",ftab(2*R,20,.34)); dw("WaG",ftab(RB+R,26,.95))
        X=[];Y=[]
        for r in range(5):
            for i in range(4): X.append(44+i*14.2+(7. if r%2 else 0)); Y.append(80-4.6-r*9.1)
        dw("WaX0",np.array(X)*256); dw("WaY0",np.array(Y)*256); f.write(f"!WAN = {len(X)}\n!WAFL = {80*256}\n")
        # colours: 4 brick tones, front / side / light edge
        T=[(.62,.17,.09),(.70,.24,.12),(.52,.13,.08),(.66,.30,.16)]; P=np.zeros(256,int); col=[]
        for i,t in enumerate(T):
            t=np.array(t); q=[tone(t*k+np.array([.0,.01,.03])*m)*255 for k,m in((.95,1),(1.10,1),(.24,1.6),(1.7,1.5))]; P[1+i*4:5+i*4]=to15(np.array(q)); col.append([(1+i*4)|(2+i*4)<<8,(3+i*4)*257,(4+i*4)*257])
        dw("WaCo",[[col[(i*7+i//4)%4][k] for i in range(len(X))] for k in range(3)])
        P[129]=0x7fff; P[130]=0x5ef7
        ob=np.zeros((32,128),int); y,x=np.mgrid[:32,:32]; e=((x-15.5)**2+(y-15.5)**2)/16.**2; zz=np.sqrt(np.clip(1-e,0,1)); n=np.stack([(x-15.5)/16,-(y-15.5)/16,zz],-1); L=np.array([-.5,.62,.6]); d=np.clip(n@L,0,1)[...,None]; up=np.clip(n[...,1:2],-1,1); b=tone(np.array([.16,.17,.20])*(d*1.2+.12)+np.array([.35,.45,.62])*np.clip(up,0,1)**2*.35+np.array([.45,.30,.18])*np.clip(-up,0,1)**1.5*.4+d**26*1.3)*255; pb=kmeans(b[e<1],15); ob[:,:32]=np.where(e<1,nearest(b,pb)+1,0); yy,xx=np.mgrid[:8,:8]; ob[:8,32:40]=np.where((np.hypot(xx-3.5,yy-3.5)<2.6),np.where(np.hypot(xx-3.0,yy-3.0)<1.1,14,4),0); lum=np.argsort(pb.sum(1)); ob[:8,32:40]=np.where(ob[:8,32:40]==14,lum[-3]+1,np.where(ob[:8,32:40]==4,lum[3]+1,0))
        P[145:145+15]=to15(pb); open(OUT+"wall_obj.bin","wb").write(b"".join(planar(ob[a_:a_+8,b_:b_+8],4) for a_ in range(0,32,8) for b_ in range(0,128,8))); open(OUT+"wall_pal.bin","wb").write(words(P)); g=[]
        for v in range(0,204,3):
            t=np.clip((v-24)/160,0,1); q=hue15(np.array([10.,17.,24.])*(1-t)+np.array([28.,25.,20.])*t) if v<184 else hue15(np.array([15.,13.5,12.])*(1+(v-184)*.012)); q=int(q[0]|q[1]<<5|q[2]<<10); g.append(bytes([3,0,0,q&255,q>>8]))
        open(OUT+"wall_g.bin","wb").write(b"".join(g)+b"\0")
