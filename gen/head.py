# a real stone head, rebuilt from 67 photos (see photogrammetry/), turned into about 7000 small splats, fitted by rendering them exactly as the console will and correcting them
from lib import *; from scipy.ndimage import gaussian_filter
m=np.load("head_model.npz"); R,T,Y=m["R"].astype(float),m["T"]/65535.,m["Y"]; NY,NA=R.shape; W_,H_=64,88; NS=256; P=.17; RQ=2.; LOD=38
wr=("nearest","wrap"); rs=gaussian_filter(R,(3,14),mode=wr); w=np.clip((22-np.arange(NY))/8,0,1)[:,None]; R=R*(1-w)+rs*w; ytop=5; S=1.97/81; CY=41.; YC=(Y[ytop]+Y[-1])/2
f=2*np.pi*np.arange(NA)/NA; BL=gaussian_filter(R,(9,9),mode=wr); ao=np.clip(1+(R-BL)*14,.25,1.3); RX=BL+(gaussian_filter(R,.5,mode=wr)-BL)*1.45      # curls a little deeper for the light than they are
da=np.stack([np.roll(RX,-1,1)*np.cos(f+f[1])-np.roll(RX,1,1)*np.cos(f-f[1]),0*R,np.roll(RX,-1,1)*np.sin(f+f[1])-np.roll(RX,1,1)*np.sin(f-f[1])],-1); dR=np.gradient(RX,axis=0); dv=np.stack([dR*np.cos(f),np.full(R.shape,np.gradient(Y)[5]),dR*np.sin(f)],-1); n=np.cross(da,dv); n/=np.linalg.norm(n,axis=-1,keepdims=True); rad=np.stack([np.cos(f)+0*R,0*R,np.sin(f)+0*R],-1); n*=np.median(np.sign((n*rad).sum(-1)))
U=3; up=lambda x:cv2.resize(np.concatenate([x[:,-2:],x,x[:,:2]],1).astype(np.float32),None,fx=U,fy=U,interpolation=1)[:,2*U:-2*U]
k=slice(ytop,NY); AA=(2*np.pi*(np.arange(NA*U)+.5-U/2)/(NA*U)+0*up(R[k])); RR=up(R[k]); YY=up(np.repeat(Y[k][:,None],NA,1)); TT=up(T[k]*ao[k][...,None]); NN=up(n[k]); t=np.linspace(.02,1,60)[:,None]
cap=[np.repeat(AA[:1],60,0),RR[:1]*t,YY[:1]+0*t+.02*(1-t**2),np.repeat(TT[4:5],60,0)*.9,np.repeat(np.array([[[0,1.,0]]]),60,0)*np.ones((60,NA*U,3))*.8+.2*NN[:1]]
A_,R_,Y_=[np.concatenate([c.ravel(),d.ravel()]) for c,d in((cap[0],AA),(cap[1],RR),(cap[2],YY))]; T_=np.concatenate([cap[3].reshape(-1,3),TT.reshape(-1,3)]); N_=np.concatenate([cap[4].reshape(-1,3),NN.reshape(-1,3)]); N_/=np.linalg.norm(N_,axis=1,keepdims=True)
def light(T,n):
    al=T/T_.mean()*.52; k=np.array([-.66,.52,.54]); k/=np.linalg.norm(k); r=np.array([.93,.12,-.38]); r/=np.linalg.norm(r); kd=np.clip((n@k),0,1)[...,None]; rd=np.clip((n@r),0,1)[...,None]; am=(.5+.5*n[...,1:2]); return al*(kd**1.25*np.array([1.75,1.22,.74])+rd**1.3*np.array([.16,.60,1.15])*1.5+am*np.array([.07,.07,.13])+.012)
tone=lambda c:(1-np.exp(-c*1.5))**(1/1.7)
def turned(nr,th): na=np.arctan2(nr[:,2],nr[:,0])+th; h=np.hypot(nr[:,0],nr[:,2]); return np.stack([h*np.sin(na),nr[:,1],h*np.cos(na)],-1)
def dense(th,ss=3):
    a=A_+th; x=R_*np.sin(a); d=R_*np.cos(a); y=(Y_-YC)*np.cos(P)-d*np.sin(P); z=d*np.cos(P)+Y_*np.sin(P); X=np.floor(W_/2*ss+x/S*ss).astype(int); V=np.floor(CY*ss-y/S*ss).astype(int); k=np.where((X>=0)&(X<W_*ss)&(V>=0)&(V<H_*ss))[0]; o=k[np.argsort(z[k],kind="stable")]; b=np.full((H_*ss,W_*ss),-1); b[V[o],X[o]]=o; return b
ORD=np.array([v for i in range(64,0,-1) for v in(-i,i-1)])
SXx=lambda a,r:np.round(r/RQ*np.sin((a+.5)*2*np.pi/NS)).astype(int); SXy=lambda a,r:np.round(r/RQ*np.cos((a+.5)*2*np.pi/NS)*np.sin(P)).astype(int)
class Set:
    def __init__(s,a,r0,y0,pr): s.sec=np.floor(a/(2*np.pi)*NS).astype(int)%NS; s.r=np.round(r0/S*RQ).astype(int); s.row=np.round(CY-(y0-YC)*np.cos(P)/S-.5).astype(int); s.pr=pr; o=lambda q:q[np.argsort(s.row[q],kind='stable')]; s.idx=[[o(np.where((s.sec==i)&(pr==1))[0]),o(np.where((s.sec==i)&(pr==0))[0])] for i in range(NS)]
LIM=[99,0]
def render(S_,th):
    im=np.full((H_+16)*W_,-1); LIM[:]=[min(LIM[0],99),LIM[1]]
    for a in ORD:
        for q in S_.idx[(a-th)%NS][:2 if -LOD<=a<LOD else 1]:
            if len(q)==0: continue
            yy_=S_.row[q]+SXy(a,S_.r[q]); LIM[:]=[min(LIM[0],yy_.min()),max(LIM[1],yy_.max())]
            b=(yy_+8)*W_+np.clip(W_//2+SXx(a,S_.r[q]),1,W_-1)
            for dy in((0,1) if -LOD<=a<LOD else (-1,0,1)):
                for dx in(-1,0): im[b+dy*W_+dx]=q
    return im.reshape(H_+16,W_)[8:H_+8]
if __name__=="__main__":
    rg=np.random.default_rng(1); SP=1.32; RSP=1.22; out=[]
    def addrow(y,ro,off): n_=max(6,2*int(2*np.pi*np.median(ro)/S/SP/2)); a=(np.arange(n_)+off)/n_*2*np.pi; i=(a/(2*np.pi)*NA).astype(int)%NA; return a,ro[i],np.full(n_,y),(np.arange(n_)+int(off*2))%2
    ny=int((Y[ytop]-Y[-1])*np.cos(P)/S/RSP)+1
    for j in range(ny): yy=Y[ytop]+(Y[-1]-Y[ytop])*j/(ny-1); i=int(round((yy-Y[0])/(Y[1]-Y[0]))); out.append(addrow(yy,R[min(i,NY-1)],(j%2)*.5))
    for q in(.8,.55,.3,.1): out.append(addrow(Y[ytop]+.015,R[ytop]*q,rg.random()))
    a,r0,y0,pr=[np.concatenate([o[i] for o in out]) for i in range(4)]; st=Set(a,r0,y0,pr); D=[(th,dense((th+.0)*2*np.pi/NS)) for th in range(0,256,4)]; ss=3; NR=8
    for rd in range(NR):
        cnt=np.zeros(len(a)); al=np.zeros((len(a),3)); nr=np.zeros((len(a),3)); miss=[]; mp=[]; bad=0
        for th,b in D:
            im=render(st,th); I=np.repeat(np.repeat(im,ss,0),ss,1); k=(b>=0)&(I>=0); np.add.at(cnt,I[k],1/9); np.add.at(al,I[k],T_[b[k]]/9); np.add.at(nr,I[k],N_[b[k]]/9); cov=(b>=0).reshape(H_,ss,W_,ss).mean((1,3)); h=(cov>.4)&(im<0); g_=np.pad(im>=0,1); inn=h&g_[1:-1,:-2]&g_[1:-1,2:]&(g_[:-2,1:-1]|g_[2:,1:-1]); bad+=inn.sum(); h=inn if rd>=2 else h; v,x=np.where(h); miss.append(b[v*ss+1,x*ss+1]); mp.append(np.abs(x-32)>18)
        ms=np.concatenate(miss); mp=np.concatenate(mp)[ms>=0]; ms=ms[ms>=0]; vis=np.mean([sum(len(q) for a_ in ORD for q in st.idx[(a_-th)%NS][:2 if -LOD<=a_<LOD else 1]) for th in range(0,256,16)]); print("round",rd,"splats",len(a),"drawn per picture %.0f"%vis,"holes %.1f"%(bad/len(D)),"useless",(cnt<1.2).sum())
        if rd==NR-1: break
        keep=cnt>=(1.2 if rd<2 else .25); u,i_=np.unique(ms,return_index=True); s=rg.permutation(len(u))[:500]; add=u[s]; a=np.r_[a[keep],A_[add]%(2*np.pi)]; r0=np.r_[r0[keep],R_[add]]; y0=np.r_[y0[keep],Y_[add]]; pr=np.r_[pr[keep],mp[i_[s]].astype(int)]; st=Set(a,r0,y0,pr)
    print("rows used",LIM); assert LIM[0]>=1 and LIM[1]<=H_-2
    al/=np.maximum(cnt,1e-6)[:,None]; nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
    # each splat's colour at 32 of the angles it can be drawn at; 256 kinds of answer to the light are enough
    ANG=np.arange(-64,64); base=(st.sec+.5)*2*np.pi/NS; resp=np.stack([tone(light(al,turned(nr,(g+.5)*2*np.pi/NS-base))) for g in ANG[::4]],1).reshape(len(a),-1).astype(np.float32); cv2.setRNGSeed(5); _,mat,ce=cv2.kmeans(resp,256,None,(3,60,1e-4),2,cv2.KMEANS_PP_CENTERS); mat=mat.ravel(); ce=ce.reshape(256,32,3)
    CT=np.stack([np.stack([np.interp(ANG,ANG[::4],ce[q,:,c]) for c in range(3)],-1) for q in range(256)],1)*255      # angle, kind, rgb
    use=np.repeat(CT.reshape(-1,3)[None],1,0)[0]; pal=kmeans(use[rg.choice(len(use),40000)],250); slot=np.array([i for i in range(1,256) if not 128<=i<=132])[:len(pal)]
    q1=nearest(CT.reshape(-1,3),pal); e2=2*CT.reshape(-1,3)-pal[q1]; q2=nearest(np.clip(e2,-20,275),pal); far=((pal[q1]-pal[q2])**2).sum(1)>45**2; q2=np.where(far,q1,q2); C1=q1.reshape(128,256); C2=q2.reshape(128,256); print("colours",len(pal))
    np.savez("/tmp/head.npz",C1=C1,C2=C2,pal=pal,mat=mat,sec=st.sec,r=st.r,row=st.row,pr=pr)
    # ---- console data
    BIAS=64*9+40; CV=0x800      # table offsets are all positive, so no carry is ever left behind
    sx=np.zeros((128,128),int)
    for g in range(-64,64): sx[g+64]=SXx(g,np.arange(128))+64*SXy(g,np.arange(128))+BIAS
    assert sx.min()>=0; open(OUT+"head_x.bin","wb").write(words(sx))
    ct=slot[C1]|slot[C2]<<8; open(OUT+"head_c.bin","wb").write(words(ct))
    ptr=[]; banks=[]
    for h in(0,1):
        B=[];Q=[];M=[]
        for s in range(h*128,h*128+128):
            ptr.append(len(B)*2)
            for q in st.idx[s]:
                for i in q: B.append(CV+(st.row[i]-1)*64+31-BIAS+(0)); Q.append(st.r[i]*2); M.append(mat[i]*2)
                B.append(0xffff); Q.append(0); M.append(0)
        banks.append((B,Q,M))
    ml=max(len(b[0]) for b in banks); print("longest bank",ml*6)
    for h,b in enumerate(banks): open(OUT+f"head_d{h}.bin","wb").write(b"".join(words([v&0xffff for v in x]+[0]*(ml-len(x))) for x in b))
    open(OUT+"head_p.bin","wb").write(words(ptr))
    pa=np.zeros(256,int); pa[slot]=to15(pal); pa[129]=0x7fff; pa[130]=0x5ef7; open(OUT+"head_pal.bin","wb").write(words(pa))
    code=[[],[]]; HM=0x8000
    for i,g in enumerate(ORD):
        c=[f"HR{g+64}:"," lda.l $7e0060",f" clc\n adc.w #{(g)&0xff}"," and.w #$00ff"," tax"," lda.l HeadB,x"," xba\n pha\n plb\n plb"," txa\n asl\n tax"," lda.l HeadP|$800000,x"," tay"]
        for ps in range(2 if -LOD<=g<LOD else 1):
            c.append(f".l{ps}")
            for u in range(4): c.append(f" lda.w $8000+{u*2},y\n bmi .e{ps}{u}\n ldx.w $8000+{ml*2+u*2},y\n adc.l HeadX|$800000+{(g+64)*256},x\n tcd\n ldx.w $8000+{ml*4+u*2},y\n lda.l {'HeadC0' if g<0 else 'HeadC1'}|$800000+{(g+64)%64*512},x\n"+("" if -LOD<=g<LOD else " sta.b $00\n")+" sta.b $40\n sta.b $80")
            c.append(" tya\n clc\n adc.w #8\n tay"); c.append(f" jmp .l{ps}")
            if ps==0 and -LOD<=g<LOD: c+=[".e03 iny\n iny",".e02 iny\n iny",".e01 iny\n iny",".e00 iny\n iny"]
            else: c+=[f".e{ps}3",f".e{ps}2",f".e{ps}1",f".e{ps}0"]
        code[0 if i<64 else 1].append("\n".join(c)+("\n" if i!=63 else "\n jml HeadR2|$800000\n"))
    open(OUT+"head_r1.asm","w").write("HeadR1:\n"+"\n".join(code[0])); open(OUT+"head_r2.asm","w").write("HeadR2:\n"+"\n".join(code[1])+" rtl\n")
    # backdrop: a dark studio
    g=[to15(tone(np.array([.010,.018,.045])*(1-v)+np.array([.10,.040,.030])*v**2.2)*255) for v in np.linspace(0,1,52)]; open(OUT+"head_g.bin","wb").write(b"".join(bytes([4,0,0,int(c)&255,int(c)>>8]) for c in g)+b"\0")
    mp=np.full((128,128),255); 
    for y in range(11):
        for x in range(8): mp[40+x,40+y]=y*8+x      # the picture lies on its side in video memory
    open(OUT+"head_m.bin","wb").write(mp.astype(np.uint8).tobytes())
    oo=[]
    for th in(-52,-20,10,60):
        im=render(st,th%256); q=np.zeros((H_,W_,3)); 
        rel=((st.sec+th+64)%256); rel=np.where(rel<128,rel,0); hh=im>=0; ii=im[hh]; xs=np.where(hh)[1]; q[hh]=np.where((xs&1)[:,None]==0,pal[C1[rel[ii],mat[ii]]],pal[C2[rel[ii],mat[ii]]]); b=dense((th%256)*2*np.pi/NS); c=tone(light(T_,turned(N_,th*2*np.pi/NS)))*255; g=np.zeros((H_*3,W_*3,3)); g[b>=0]=c[b[b>=0]]; oo.append(np.vstack([cv2.resize(q,None,fx=5,fy=5,interpolation=0),cv2.resize(cv2.resize(g,(W_,H_),interpolation=cv2.INTER_AREA),(W_*5,H_*5),interpolation=0)]))
    cv2.imwrite("/tmp/ph.png",np.clip(np.hstack(oo),0,255).astype(np.uint8)[...,::-1])
