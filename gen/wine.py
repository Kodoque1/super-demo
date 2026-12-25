# red wine: tables, code and pictures. see wine_model.py for the liquid itself, wine_draw.py for the glass
import numpy as np,wine_model as WM,wine_code as WC,wine_draw as DR
from wine_model import *
OUT="../build/"; words=lambda a:np.asarray(a).astype(np.int64).astype('<u2').tobytes()
LAT=6; NPIC=int(288/EVERY)+6
FREE=[("7d",0x8000,32700),("fe",0x8000,32700),("0d",0,32700),("0e",0,30000),("6d",0,29500),("7c",0,29000),("6f",0,26000),("0a",0,20000),("60",0,20000),("61",0,20000),("62",0,20000),("66",0,20500)]
class Rom:
    def __init__(s): s.b={k:[c,[]] for k,_,c in FREE}; s.n=0
    def put(s,data,name=None):
        for k,_,c in FREE:
            if s.b[k][0]>=len(data)+2: s.b[k][0]-=len(data); n=name or f"WzB{s.n}"; s.n+=1; s.b[k][1].append((n,data)); return n
        raise SystemExit("wine: no room")
    def write(s):
        for k,st,c in FREE:
            blob=b"".join(d for _,d in s.b[k][1]); open(OUT+f"wine_x{k}.bin","wb").write(blob); o=0
            with open(OUT+f"wine_x{k}.asm","w") as f:
                for n,d in s.b[k][1]: f.write(f"{n}: incbin wine_x{k}.bin:${o:x}..${o+len(d):x}\n"); o+=len(d)
        print("wine: rom used",sum(c-s.b[k][0] for k,_,c in FREE)//1024,"KB of",sum(c for *_,c in FREE)//1024)
def dw(f,nm,a): f.write(nm+":\n"+"".join(" dw "+",".join("$%04x"%(int(v)&65535) for v in a[i:i+32])+"\n" for i in range(0,len(a),32)))
if __name__=="__main__":
    F,o=run(); cams=DR.cams(); used=set()
    for th,ps in cams: used|=set(DR.lists(th,ps)[0])
    open(OUT+"wine_sim.asm","w").write(WC.sim()); rows,n1,n2=WC.surface(used); open(OUT+"wine_rows.asm","w").write(rows+WC.camera()+WC.spray())
    d=np.arange(-2048,2048,2)/512.; h_=np.arange(0,2048,2); th_=np.maximum(0,8-(h_-WC.BI)/32.); th_=np.where((h_<WC.BI)|(h_>=WC.BI+256),0,np.round(th_)).astype(int)*257
    with open(OUT+"wine_tab.asm","w") as f:
        dw(f,"WineTF",[L.tf(v) for v in range(-4096,4096,2)]); dw(f,"WineTX",64*np.clip(np.round(15.5+8*d*DR.GAIN),0,31)); dw(f,"WineTZ",2*np.clip(np.round(15.5+12*d*DR.GAIN),0,31)); dw(f,"WineTH",th_); dw(f,"WineSq",[L.S2(v-WC.BI) for v in range(0,3600,2)]); f.write("WineSqE:\n")
        dw(f,"WineFo",[v for q in F for v in q]); q=o[0]; dw(f,"WineIH",[int(v)+WC.BI for v in q['h'].ravel()]); dw(f,"WineIU",q['U'].ravel()); dw(f,"WineIW",q['W'].ravel()); dw(f,"WineIL",(q['h']+FLO+WC.LB).ravel())
        X,Z,a=hand(); d2=lambda u:np.gradient(np.gradient(u)*60)*60; ax,az=d2(X),d2(Z); k=(EVERY/60.)**2*16; dw(f,"WineDa",[int(round(v)) for p in range(NPIC+2) for i in [slice(int(PRE+p*EVERY),int(PRE+p*EVERY+EVERY))] for v in((-ax[i]*np.cos(a[i])+G_*np.sin(a[i])).mean()*k,-az[i].mean()*k)])
    with open(OUT+"wine_def.inc","w") as f: f.write(f"!WSTEP = {int(EVERY)}\n!wDEP = ${WC.DEP:04x}\n!wUA = ${WC.UA:04x}\n!wWA = ${WC.WA:04x}\n!wLP = ${WC.LP:04x}\n!wDR = ${WC.DR:04x}\n!wSB = ${WC.SB:04x}\n!wND = {WC.ND}\n")
    # ---------------- the picture
    rom=Rom(); st=DR.steps(); code=WC.draw(dict(ncol=DR.ncol)); ptrs=[]; ends=np.cumsum([len(c) for c in st]); starts=np.r_[0,ends[:-1]]; k8=lambda v:int(np.clip(round(256*v),-255,255))
    for th,ps in cams:
        ct=np.cos(th); Yl,Of,Fl,Tl=DR.lists(th,ps); C,ins=DR.empty(th,ps); E=C[:,22:106]; bt=[]
        for c in DR.cols: r=np.where(ins[:,c:c+2].all(1))[0]; bt.append((r.max()+1)*16 if len(r) else 0)
        ptrs.append([rom.put(d) for d in(words([96*r+2*p for r,p in Yl]),words(Of),words(Fl),words(Tl),words(DR.surf(th,ps).astype(int).ravel()*257),E.tobytes(),words(bt))]+[k8(ct),DR.HB+4*k8(ct),k8(np.cos(ps)),k8(np.sin(ps)),k8(np.sin(th)),k8(ct)])
    rom.write(); pic=[int(round((DR.NC-1)*DR.ss(((p*EVERY)/288-.02)/.78))) for p in range(NPIC)]
    with open(OUT+"wine_pic.asm","w") as f:
        f.write(code); dw(f,"WdCam",[33*c for c in pic]); f.write("WdCT:\n"+"".join(" dl "+",".join(q+"|$800000" for q in p[:7])+"\n dw "+",".join(str(v&65535) for v in p[7:])+"\n" for p in ptrs))
        dw(f,"WdEnd",2*ends); dw(f,"WdMid",[2*(s+len(c)//2) for s,c in zip(starts,st)])
    with open(OUT+"wine_hand.asm","w") as f:
        H=[]
        for fr in range(300):
            i=min(max(fr-LAT,0),287)+PRE; th,ps=DR.camq(DR.ss((max(fr-LAT,0)/288-.02)/.78)); zm=.95+.05*DR.ss((fr/288-.3)/.5); r=a[i]*np.cos(ps); s_=128/zm; xs=X[i]*np.cos(ps)-Z[i]*np.sin(ps); zs=X[i]*np.sin(ps)+Z[i]*np.cos(ps); H+=[round(-s_*np.sin(r)),round(s_*np.cos(r)),round(364-(128+1.5*xs)),round(384-(119-1.5*zs*np.sin(th)))]
        dw(f,"WineHand",H); bg=[DR.backdrop(th) for th,_ in cams]
        for i,b in enumerate(bg): f.write(f"WgA{i}: db 24,$20,$40,"+",".join(f"{n},{32|r},{64|g}" for n,r,g,_ in b)+f",1,$20,$40,0\nWgB{i}: db 24,$80,"+",".join(f"{n},{128|q}" for n,*_,q in b)+",1,$80,0\n")
        f.write("WineGr: dw "+",".join(f"WgA{c},WgB{c}" for c in pic)+"\n")
    open(OUT+"wine_body.bin","wb").write((DR.body()).astype(np.uint8).tobytes()); P=DR.palette(); P[129]=0x7fff; P[130]=0x5ef7; open(OUT+"wine_pal.bin","wb").write(words(P)); open(OUT+"wine_g.bin","wb").write(b"\x18\0\0\0\0\0")
    np.save("/tmp/wine_ref.npy",np.array([np.stack([q['h'],q['U'],q['W']]) for q in o])); print("wine: steps in depth",int(ends[-1]),"places",n1,"pictures",NPIC)
