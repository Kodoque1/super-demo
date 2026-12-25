import numpy as np, cairocffi as cairo, cv2, math
W,H=256,224; OUT="../build/"
def hx(s,a=1): return (int(s[0:2],16)/255,int(s[2:4],16)/255,int(s[4:6],16)/255,a)
def rgb(s): return np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
def to15(c):
    c=np.clip(np.round(np.asarray(c,float)*31/255),0,31).astype(int); return c[...,0]|c[...,1]<<5|c[...,2]<<10
def from15(v): v=np.asarray(v); return np.stack([(v&31),(v>>5&31),(v>>10&31)],-1)*255//31
def words(a): return np.asarray(a,dtype='<u2').tobytes()
class Cv:
    def __init__(s,w,h,ss=4):
        s.w,s.h,s.ss=w,h,ss; s.sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w*ss,h*ss); s.c=cairo.Context(s.sf); s.c.scale(ss,ss); s.c.set_line_cap(1); s.c.set_line_join(1)
    def fill(s,col,a=1,line=None,lw=1):
        c=s.c; c.set_source_rgba(*(hx(col,a) if isinstance(col,str) else col))
        if line: c.fill_preserve(); c.set_source_rgba(*hx(line)); c.set_line_width(lw); c.stroke()
        else: c.fill()
    def ell(s,x,y,rx,ry,rot=0):
        c=s.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(rx,ry); c.new_path(); c.arc(0,0,1,0,2*math.pi); c.restore()
    def rrect(s,x,y,w,h,r):
        c=s.c; c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
    def lin(s,x0,y0,x1,y1,stops):
        g=cairo.LinearGradient(x0,y0,x1,y1)
        for p,col in stops: g.add_color_stop_rgba(p,*(hx(col) if isinstance(col,str) else col))
        s.c.set_source(g)
    def rad(s,x,y,r,stops):
        g=cairo.RadialGradient(x,y,0,x,y,r)
        for p,col in stops: g.add_color_stop_rgba(p,*(hx(col) if isinstance(col,str) else col))
        s.c.set_source(g)
    def get(s):
        a=np.frombuffer(s.sf.get_data(),np.uint8).reshape(s.h*s.ss,s.w*s.ss,4).astype(float)
        a=a.reshape(s.h,s.ss,s.w,s.ss,4).mean((1,3)); al=a[...,3:4]; col=np.where(al>0,a[...,:3]*255/np.maximum(al,1e-6),0)[...,::-1]
        return np.clip(col,0,255),al[...,0]/255
def kmeans(px,n,seed=1):
    px=np.float32(px); u=np.unique(np.round(px*31/255),axis=0)
    if len(u)<=n: return u*255/31
    cv2.setRNGSeed(seed); _,_,c=cv2.kmeans(px,n,None,(3,40,.3),3,cv2.KMEANS_PP_CENTERS); return np.round(c*31/255)*255/31
def nearest(px,pal): 
    s=px.shape[:-1]; p=px.reshape(-1,3).astype(np.float32); pal=np.float32(pal); o=np.empty(len(p),int)
    for i in range(0,len(p),20000): o[i:i+20000]=((p[i:i+20000,None]-pal[None])**2).sum(2).argmin(1)
    return o.reshape(s)
def planar(t,bpp):    # 8x8 tile -> snes bitplanes
    b=bytearray()
    for p in range(0,bpp,2):
        for y in range(8):
            for q in(p,p+1): b.append(int(sum(((int(t[y,x])>>q)&1)<<(7-x) for x in range(8))))
    return bytes(b)
def tilemap(idx,bpp,base=0,pals=None,prio=0,flips=True):   # dedupe with flips -> (tiles, map32x32 words)
    tiles=[];seen={};m=np.zeros((32,32),int)
    for ty in range(28):
        for tx in range(32):
            t=idx[ty*8:ty*8+8,tx*8:tx*8+8]; hit=None
            for f,(tt) in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1]) if flips else (t,)):
                k=tt.tobytes()
                if k in seen: hit=(seen[k],f); break
            if hit is None: seen[t.tobytes()]=len(tiles); hit=(len(tiles),0); tiles.append(planar(t,bpp))
            n,f=hit; m[ty,tx]=(n+base)|(f<<14)|((pals[ty,tx] if pals is not None else 0)<<10)|prio<<13
    return b"".join(tiles),len(tiles),m
# --- 5x7 font, drop-shadowed into 8x8
G={'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11110 10001 10001 10001 10001 10001 11110",'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",'G':"01110 10001 10000 10111 10001 10001 01110",'H':"10001 10001 10001 11111 10001 10001 10001",'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",'W':"10001 10001 10001 10101 10101 11011 10001",'X':"10001 10001 01010 00100 01010 10001 10001",'Y':"10001 10001 01010 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",'2':"01110 10001 00001 00110 01000 10000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",'6':"01110 10000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00001 01110",
'.':"00000 00000 00000 00000 00000 01100 01100",',':"00000 00000 00000 00000 01100 00100 01000",'!':"00100 00100 00100 00100 00100 00000 00100",'?':"01110 10001 00001 00110 00100 00000 00100","'":"00100 00100 01000 00000 00000 00000 00000",'-':"00000 00000 00000 11111 00000 00000 00000",':':"00000 01100 01100 00000 01100 01100 00000",'*':"00000 01010 11111 11111 01110 00100 00000",'+':"00000 00100 00100 11111 00100 00100 00000",'/':"00000 00010 00100 00100 01000 01000 00000",'(':"00100 00100 11111 01110 01110 01010 00000",')':"01110 10001 10001 10001 01110 00000 00000",'=':"00000 01110 11111 11111 11111 01110 00000"}
def font():     # 64 chars, ascii 32..95; colours: 1 ink, 2 soft ink (lower half), 3 shadow
    S=np.zeros((32,128),int)
    for i in range(64):
        g=G.get(chr(32+i)); 
        if not g: continue
        c=np.zeros((8,8),int)
        for y,r in enumerate(g.split()):
            for x,b in enumerate(r):
                if b=='1': 
                    for dy,dx in((1,1),(1,0),(0,1),(0,-1),(1,-1),(-1,0),(-1,1),(-1,-1)):
                        if 0<=y+dy<8 and x+1+dx<8 and c[y+dy,x+1+dx]==0: c[y+dy,x+1+dx]=3
        for y,r in enumerate(g.split()):
            for x,b in enumerate(r):
                if b=='1': c[y,x+1]=1 if y<4 else 2
        S[(i//16)*8:(i//16)*8+8,(i%16)*8:(i%16)*8+8]=c
    return S
class Sheet:       # 128 x 96 px OBJ sheet: font in rows 0-3, then 16x16 cells
    def __init__(s): s.a=np.zeros((96,128),int); s.a[:32]=font(); s.n=0
    def cell(s,n): return 32+(n//8)*16,(n%8)*16
    def put(s,idx):   # idx (16k x 16m) -> cell number of first; rows of cells laid out sequentially
        h,w=idx.shape; first=s.n
        for y in range(0,h,16):
            for x in range(0,w,16):
                cy,cx=s.cell(s.n); s.a[cy:cy+16,cx:cx+16]=idx[y:y+16,x:x+16]; s.n+=1
        assert s.n<=32,s.n; return first
    def put8(s,cell,q,idx): cy,cx=s.cell(cell); s.a[cy+(q//2)*8:cy+(q//2)*8+8,cx+(q%2)*8:cx+(q%2)*8+8]=idx
    def bytes(s): return b"".join(planar(s.a[y:y+8,x:x+8],4) for y in range(0,96,8) for x in range(0,128,8))
    @staticmethod
    def tile(n,q=0): return 0x40+ (4+(n//8)*2+(q//2))*16+(n%8)*2+q%2   # char number in OBJ table 2
def quant(cv,pal,th=.5):    # canvas -> 4bpp indices 1..15 with given palette list
    col,al=cv.get(); return np.where(al>=th,nearest(col,pal)+1,0)
FONTPAL=[rgb("ffffff"),rgb("ffe9b8"),rgb("2a1c3f")]
