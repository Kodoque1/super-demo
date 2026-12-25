# long hair: tables, head pictures, code. see hair_model.py for the scene and the numbers, hair_sim.c for what the console computes, hair_code.py for its code
import numpy as np,hair_model as M,hair_code as HC
from hair_model import *
from scipy.cluster.vq import kmeans2
OUT="../build/"; words=lambda a:np.asarray(a).astype(np.int64).astype('<u2').tobytes()
FREE=[("90",32700),("38",32700),("3a",32700),("3b",32700),("74",19900),("39",15000),("02",17000)]
class Rom:      # puts every block into the first bank with room
    def __init__(s): s.b={k:[c,[]] for k,c in FREE}; s.head={}
    def put(s,name,data):
        for k,_ in FREE:
            if s.b[k][0]>=len(data): s.b[k][0]-=len(data); s.b[k][1].append((name,data)); return k
        raise SystemExit("hair: no room for "+name)
    def write(s):
        for k,c in FREE:
            o=0; open(OUT+f"hair_x{k}.bin","wb").write(b"".join(q for _,q in s.b[k][1]))
            with open(OUT+f"hair_x{k}.asm","w") as f:
                for n,q in s.b[k][1]:
                    e=o+len(q)
                    if q[:2]==b"@@": f.write(f"{n}: dw {n}+{2+s.head[n]}\n"); o+=2; f.write(f" incbin hair_x{k}.bin:${o:x}..${e:x}\n")      # a head begins with the address of its dots
                    else: f.write(f"{n}: incbin hair_x{k}.bin:${o:x}..${e:x}\n")
                    o=e
        print("hair: rom used",sum(c-s.b[k][0] for k,c in FREE)//1024,"KB of",sum(c for _,c in FREE)//1024)
SLOT=np.array([v for v in range(90,256) if v not in(129,130,131)])
def backdrop(): # 176 lines, the error of every line handed to the next, so that no band shows
    y=np.arange(176)[:,None]/2.; r=np.exp(-((y-44)/46.)**2); c=tone(np.array([.006,.012,.020])+r*np.array([.020,.050,.062])*.75)/255*31; e=np.zeros(3); o=[]
    for v in c: q=np.round(v+e); e=(v+e-q)*.9; o.append(int(q[0])|int(q[1])<<5|int(q[2])<<10)
    return o
to15=lambda c:(lambda v:v[...,0]|v[...,1]<<5|v[...,2]<<10)(np.clip(np.round(np.asarray(c)/255*31),0,31).astype(int))
def pictures(rom):      # the head in every pose: hair on the ramp, skin on 163 colours of its own (129 to 131 belong to the caption)
    z=np.load("hair_heads.npz"); P_,sk,ins,lv=z["poses"],z["skin"],z["inside"],z["level"]; s=ins&(lv==0); px=sk[s].astype(float); np.random.seed(2); c,l=kmeans2(px,163,iter=30,minit='++'); o=np.argsort(c.sum(1)); inv=np.empty(len(o),int); inv[o]=np.arange(len(o)); img=np.zeros(ins.shape,np.uint8); img[s]=SLOT[inv[l]]; h_=ins&(lv>0); img[h_]=OFFS+lv[h_]; C=c[o]; pos={}
    for n,(k,im) in enumerate(zip(P_,img)):
        sp=[];d=b""
        for y in range(88):
            x=np.where(im[y])[0]
            if not len(x): continue
            for g in np.split(x,np.where(np.diff(x)>1)[0]+1): sp+=[y*128+g[0],len(g)]; d+=im[y,g[0]:g[-1]+1].tobytes()
        pos[tuple(int(v) for v in k)]=(f"HaH{n}",im); rom.head[f"HaH{n}"]=2*len(sp)+4; rom.put(f"HaH{n}",b"@@"+words(sp+[0,0])+d)
    return pos,C
if __name__=="__main__":
    tables(); start(); X0,O0=A('X',NG,NN+1,3).copy(),A('O',NG,NN+1,3).copy(); rom=Rom(); W=lambda n,a:rom.put(n,words(a)); w2=lambda a:np.asarray(a).ravel()*2; k257=lambda a:np.asarray(a).ravel()*257
    W("HaF",A('F',6144)); W("HaSQ",A('SQ',4096)); W("HaDRG",A('DRG',4096)+4096); pos,skin=pictures(rom)
    an=[];sp=[];hd=[];ref=[];st=[]
    for p,t in enumerate(TS):
        a,s,hx,hy=pic(t); an.append(a); sp.append(s); lab,im=pos[key(t)]; hd.append((lab,hx+128*hy))
        J.step(IP(a),IP(s),0); st.append((A('X',NG,NN+1,3).copy(),A('O',NG,NN+1,3).copy())); o=np.zeros((152,128),np.uint8); J.draw(B8(o),B8(im),hx,hy); ref.append(o[32:120].copy()); 
    cnt=np.ctypeslib.as_array((ctypes.c_long*8).in_dll(J,'cnt'))/len(TS); print("hair: pictures",len(TS),"pieces %d rows %d words %d, outside %d %d"%tuple(cnt[[0,1,2,5,6]]*[1,1,1,len(TS),len(TS)]),"out of range",ci.in_dll(J,'bad').value,"pushes",list((ctypes.c_long*8).in_dll(J,'hits'))[:3])
    W("HaAnim",np.concatenate(an)); W("HaMT",A('MT',7,1024)); W("HaKA",k257(A('KA',25,128)[1:])); W("HaKB",k257(A('KB',25,128)[1:])); W("HaLM",A('LM',2,1024)); W("HaTX",w2(A('TB',2048))); W("HaTY",A('TB',2048)*64); W("HaZK",A('ZK',256)); W("HaLOG",w2(A('LOGT',1024))); W("HaEXP",A('EXPT',1024))
    wd=A('WD',NN,2,16); wt=[]
    for lie in(0,1):
        for r in(0,1):
            for i in range(NN):
                for s in range(16): a,b=int(wd[i,r,s]),int(wd[i,1-r,s]); wt+=[2*a,128*a,2*b,((a-b)>>1)*(128 if lie else 1),((a-b)&1)<<15,0,0,0]
    W("HaWT",wt); W("HaVO",[256*i if i<NN else 0 for l in range(NL) for i in range(NN+1)]); W("HaU",[((n>>2)*2+min(n&3,2))<<8 for n in range(26)]); W("HaVV",[38*(l&3) for l in range(NL) for i in range(NN+1)]); W("HaSph",np.concatenate(sp)); W("HaIX",X0[:,1:]); W("HaIO",O0[:,1:]); W("HaLC",LCI*2048)
    rom.write()
    open(OUT+"hair_code.asm","w").write(HC.sim()+HC.light()+HC.paint()+"HaHd: dl "+",".join(f"{l}|$800000" for l,_ in hd)+"\nHaHo: dw "+",".join(str(v&65535) for _,v in hd)+"\n"); open(OUT+"hair_def.inc","w").write(f"!HPIC = {len(TS)}\n!HNG = {NG}\n!HSPH = ${HC.SPH:04x}\n!HSTEP = {int(EVERY)}\n")
    P=np.zeros(256,int); r=to15(tone(ramp())); P[1:90]=r[np.clip(np.arange(1,90)-OFFS,1,63)]; P[SLOT]=to15(skin); P[129]=0x7fff; P[130]=0x5ef7; P[131]=0
    open(OUT+"hair_pal.bin","wb").write(words(P)); bg=backdrop(); g=b"".join(bytes([n,0,0,v&255,v>>8]) for n,v in [(24,bg[0])]+[(1,v) for v in bg]); open(OUT+"hair_g.bin","wb").write(g+b"\x01\0\0\0\0\0"); np.savez_compressed("/tmp/hair_ref.npz",X=np.array([q for q,_ in st]),O=np.array([q for _,q in st]),im=np.array(ref))
