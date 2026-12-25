# writes the console code of the wine: everything that can be unrolled is, every constant is in the code. bank $7F holds the numbers, the depths of the columns sit in one direct page
import numpy as np
from wine_model import N,INS,FLO,GX,GZ,RR,HW
from wine_draw import NP,NR,HB
PROF=0   # WdMark: stage of the work, for timing
def mk(n): return f'lda.w #{n}\njsl WdMark\n' if PROF else ''
class A:
    def __init__(s,n=0): s.o=[]; s.n=n
    def __call__(s,t): s.o+=[" "+l.strip() if not l.strip().endswith(":") else l.strip() for l in t.strip("\n").split("\n")]
    def lab(s,p="L"): s.n+=1; return f"Wq{p}{s.n}"
    def text(s): return "\n".join(s.o)+"\n"
h=lambda v:"$%04x"%(v&65535)
# bank $7F
UA,WA,LE,LP,DR=0x0000,0x0100,0x0200,0x0300,0x1400                # streams along and across, levels, levels of the last picture, spray
HH,SS=0x0400,0x8800                                              # the surface: heights and shades, 21 rows of 47 places
CTW,CCW,LCM=0x03f0,0x03f2,0x03f4                                            # steepness of the camera, and what it does to the heights
FR,WF,BT,SURF,DOLD=0x1ff0,0x20b0,0x2110,0x2200,0x2b00; SB=0xe800 # near edge of the wine, film on the wall, bottom of the glass, shades by slope, places to wipe, squares
BI=800; LB=2048; ND=12                                           # depths and levels are kept above zero by these; drops of spray
DEP=0x0800; dep=lambda k,i:"$%02x"%(2*(k*N+i)); at=lambda b,k,i:h(b+2*(k*N+i))
XA,ZA,TT="$f2","$f4","$f6"
row=lambda b,r,p:h(b+96*r+2*p)
DPV={n:0x70+2*i for i,n in enumerate("COL YE PS PR PO CO CS SP SA SC T1 T2 YS NN CVX JP".split())}
DPV.update(YL=0x90,OF=0x94,FL=0x98,TL=0x9c,SRF=0xa0,EIP=0xa4,BTP=0xa8,MIDY=0xac,PIC=0xae,KP=0xb0,KQ=0xb2,KS=0xb4,MW=0xb6,MD=0xb8,SW=0xba,SD=0xbc,CAM=0xbe,KC=0xc0,YK=0xc2,RND=0xc4,CAP=0xd0,CAC=0xd2)
def D_(a):
    def D(t):
        for w in sorted(DPV,key=len,reverse=True): t=t.replace("<"+w+">","$%02x"%DPV[w])
        a(t)
    return D
faces=[(k,i,t) for k in range(N) for i in range(N) if INS[k,i] for t in(0,1) if (i and INS[k,i-1] if t==0 else k and INS[k-1,i])]
def sim():        # A = place in the list of forces. one step of the liquid, as in wine_sim.c
    a=A(); a(f"WineStep:\ntax\nlda.l WineFo,x\nclc\nadc.w #4096\nsta.l $7e0000+{DEP}+{XA}\nlda.l WineFo+2,x\nclc\nadc.w #4096\nsta.l $7e0000+{DEP}+{ZA}\nphd\nlda.w #{DEP}\ntcd")
    for k,i,t in faces:
        p,q=(dep(k,i-1),dep(k,i)) if t==0 else (dep(k-1,i),dep(k,i)); db=int(FLO[k,i-1]-FLO[k,i]) if t==0 else int(FLO[k-1,i]-FLO[k,i]); V=at(UA if t==0 else WA,k,i); n_,z,s=a.lab(),a.lab(),a.lab()
        a(f"lda.b {p}\nsec\nsbc.b {q}\nclc\nadc.w {V}\nclc\nadc.b {XA if t==0 else ZA}"+(f"\nclc\nadc.w #{db}" if db else "")+f"\ntax\nlda.l WineTF,x\nbmi {n_}\nldy.b {p}\ncpy.w #{BI+1}\nbcs {s}\nbra {z}\n{n_}:\nldy.b {q}\ncpy.w #{BI+1}\nbcs {s}\n{z}:\nlda.w #0\n{s}:\nsta.w {V}")
    for k,i,t in faces:
        p,q=(dep(k,i-1),dep(k,i)) if t==0 else (dep(k-1,i),dep(k,i)); V=at(UA if t==0 else WA,k,i); n_,d=a.lab(),a.lab()
        a(f"lda.w {V}\nbeq {d}\nbmi {n_}\nclc\nadc.b {p}\ntax\nlda.b {p}\nsec\nsbc.w {V}\ntay\nlda.w {h(SB)},x\nsec\nsbc.w {h(SB)},y\nsta.b {TT}\nclc\nadc.b {q}\nsta.b {q}\nlda.b {p}\nsec\nsbc.b {TT}\nsta.b {p}\nbra {d}\n{n_}:\nclc\nadc.b {q}\ntax\nlda.b {q}\nsec\nsbc.w {V}\ntay\nlda.w {h(SB)},y\nsec\nsbc.w {h(SB)},x\nsta.b {TT}\nclc\nadc.b {p}\nsta.b {p}\nlda.b {q}\nsec\nsbc.b {TT}\nsta.b {q}\n{d}:")
    a("pld\nrtl"); return a.text()
def near():       # for the places around the glass: the closest column inside
    from scipy.ndimage import distance_transform_edt as edt
    return edt(~INS,return_indices=True)[1]
def surface(used):   # levels, their height on screen, light at every column, then the places in between
    a=A(5000); D=D_(a); K,I=near(); a(f"WdRows:\nphd\nlda.w #{DEP}\ntcd")
    for k in range(N):
        for i in range(N):
            if INS[k,i]: a(f"lda.b {dep(k,i)}\nclc\nadc.w #{int(FLO[k,i])+LB-BI}\nsta.w {at(LE,k,i)}")
    for k in range(N):
        for i in range(N):
            if not INS[k,i]: a(f"lda.w {at(LE,K[k,i],I[k,i])}\nsta.w {at(LE,k,i)}")
    # which places are needed, and what they are made of
    need=set(); nodes=set()
    def want(r,p):
        p=min(max(p,3),43)
        if (r,p) in need: return
        need.add((r,p))
        if r%2: want(r-1,p); want(r+1,p); return
        m=(p-3)%4
        if m==2: want(r,p-2); want(r,p+2)
        elif m==1: want(r,p-1); want(r,p+1)
        elif m==3: want(r,p-1); want(r,p+1)
        else: nodes.add((r//2,(p-3)//4))
    for r,p in used: want(r,p)
    out=[(k,i) for k,i in sorted(nodes) if not INS[k,i]]; ins=[(k,i) for k in range(N) for i in range(N) if INS[k,i]]
    # light: slope along and across, thin wine is lighter
    for k,i in ins:
        l,m=a.lab(),a.lab(); e=lambda kk,ii:at(LE,min(max(kk,0),N-1),min(max(ii,0),N-1))
        a(f"lda.w {e(k,i-1)}\nsec\nsbc.w {e(k,i+1)}\nclc\nadc.w #2048\ntax\nlda.l WineTX,x\nsta.b {TT}\nlda.w {e(k-1,i)}\nsec\nsbc.w {e(k+1,i)}\nclc\nadc.w #2048\ntax\nlda.l WineTZ,x\nora.b {TT}\ntax\nlda.w {h(SURF)},x\nldx.b {dep(k,i)}\ncpx.w #{BI+256}\nbcs {l}\ncmp.w #$1919\nbcs {l}\nclc\nadc.l WineTH,x\ncmp.w #$1919\nbcc {l}\nlda.w #$1919\n{l}:\nsta.w {row(SS,2*k,3+4*i)}"+(f"\nsta.w {row(SS,2*k+1,3+4*i)}" if (2*k+1,3+4*i) in need else ""))
    for k,i in out: a(f"lda.w {row(SS,2*K[k,i],3+4*I[k,i])}\nsta.w {row(SS,2*k,3+4*i)}"+(f"\nsta.w {row(SS,2*k+1,3+4*i)}" if (2*k+1,3+4*i) in need else ""))
    a("lda.w #$4200\ntcd")
    for k,i in ins:     # times the cosine of the camera's angle, on the console's multiplier
        a(f"sei\nlda.w {at(LE,k,i)}\nxba\nand.w #$ff00\nora.w {h(CTW)}\nsta.b $02\nlda.w {at(LE,k,i)}\nand.w #$ff00\nora.w {h(CTW)}\nldx.b $16\nsta.b $02\ntxa\nxba\nand.w #$00ff\nclc\nadc.b $16\ncli\nlsr a\neor.w #$ffff\nsec\nadc.w {h(CCW)}\nsta.w {row(HH,2*k,3+4*i)}")
    for k,i in out: a(f"lda.w {row(HH,2*K[k,i],3+4*I[k,i])}\nsta.w {row(HH,2*k,3+4*i)}")
    a("pld")
    order=sorted(need,key=lambda q:(q[0]%2,[0,2,1,2][(q[1]-3)%4] if q[0]%2==0 else 0,q))
    for r,p in order:
        m=(p-3)%4
        if r%2: s_=((r-1,p),(r+1,p))
        elif m==0: continue
        elif m==2: s_=((r,p-2),(r,p+2))
        else: s_=((r,p-1),(r,p+1))
        a(f"lda.w {row(HH,*s_[0])}\nclc\nadc.w {row(HH,*s_[1])}\nlsr a\nsta.w {row(HH,r,p)}")
        if r%2==0: a(f"lda.w {row(SS,*s_[0])}\nclc\nadc.w {row(SS,*s_[1])}\nlsr a\nand.w #$1f1f\nsta.w {row(SS,r,p)}"+(f"\nsta.w {row(SS,r+1,p)}" if (r+1,p) in need else ""))
    a("rtl"); return a.text(),len(need),len(out)
def draw(W):      # one picture
    a=A(20000); D=D_(a); asr="cmp.w #$8000\nror a"
    a("WdPic:"); D("jsr WdCopy"); a(mk(6)) if PROF else 0
    # ---- a film of wine stays on the wall for a while
    D(f"""
 ldx.w #0
WdF:
 lda.w {h(WF)},x
 clc
 adc.w #20
 cmp.w {h(FR)},x
 bcc WdF1
 lda.w {h(FR)},x
WdF1:
 cmp.w #$4000
 bcc WdF0
 lda.w #$4000
WdF0:
 sta.w {h(WF)},x
 and.w #$fff0
 sta.b <PR>
 lda.w {h(FR)},x
 cmp.w {h(BT)},x
 bcc WdF2
 lda.w {h(BT)},x
WdF2:
 sec
 sbc.b <PR>
 beq WdF3
 bmi WdF3
 lsr a
 lsr a
 lsr a
 cmp.w #82
 bcc WdF5
 lda.w #80
WdF5:
 sta.b <NN>
 stx.b <COL>
 lda.b <PR>
 asl a
 asl a
 asl a
 adc.b $64
 adc.w #22
 adc.b <COL>
 tay
 ldx.b <NN>
 jmp (WdFT,x)
WdFe:
 ldx.b <COL>
WdF3:
 inx
 inx
 cpx.w #{2*W['ncol']}
 bne WdF
 jmp WdCs
WdFT:
""")
    a("dw WdFe,"+",".join(f"WdFq{r}" for r in range(40)))
    for r in range(39,-1,-1): a(f"WdFq{r}:\nlda.w {h(128*r)},y\nand.w #$6060\nora.w #$9f9f\nsta.w {h(128*r)},y")
    a("jmp WdFe")
    if PROF: a("WdCs:"); a(mk(7))
    else: a("WdCs:")
    # ---- the wine: every column walks from the far wall to the near one
    def bis():
        o=[]
        for _ in range(2): l,m=a.lab(),a.lab(); o.append(f"lda.b <SW>\nclc\nadc.b <SD>\n{asr}\ntax\nlda.b <MW>\nclc\nadc.b <MD>\n{asr}\nbmi {l}\nsta.b <MW>\nstx.b <SW>\nbra {m}\n{l}:\nsta.b <MD>\nstx.b <SD>\n{m}:")
        return "\n".join(o)+f"\nlda.b <SW>\nclc\nadc.b <SD>\n{asr}\nsta.b <SW>"
    def addr(o):     # s in A -> address of its row in this column
        l=a.lab(); return f"bpl {l}\nlda.w #0\n{l}:\nand.w #$fff0\nasl a\nasl a\nasl a\nadc.b <CVX>\nsta.b <{o}>"
    D(f"""
 stz.b <COL>
 ldy.w #0
WdC:
 sty.b <YS>
 ldx.b <COL>
 lda.l WdEnd,x
 sta.b <YE>
 lda.l WdMid,x
 sta.b <MIDY>
 lda.w #$7fff
 sta.w {h(FR)},x
 txa
 clc
 adc.b $64
 adc.w #22
 sta.b <CVX>
WdDry:
 lda.b [<YL>],y
 tax
 lda.w {h(HH)},x
 cmp.b [<FL>],y
 bcs WdDn
 cmp.b [<TL>],y
 bcs WdIn
WdDn:
 iny
 iny
 cpy.b <YE>
 bne WdDry
WdNx:
 ldx.b <COL>
 cpx.w #12
 bcc WdNu
 cpx.w #{2*W['ncol']-12}
 bcc WdNw
WdNu:
 lda.w {h(FR)},x
 cmp.w #$7fff
 bne WdNw
 sty.b <YK>
 ldy.b <MIDY>
 lda.b [<YL>],y
 tax
 lda.w {h(HH)},x
 cmp.b [<TL>],y
 bcs WdNv
 lda.b [<TL>],y
 clc
 adc.b [<OF>],y
 jsr WdBody
WdNv:
 ldy.b <YK>
 ldx.b <COL>
WdNw:
 inx
 inx
 stx.b <COL>
 cpx.w #{2*W['ncol']}
 beq WdNy
 jmp WdC
WdNy:
 jmp WdLine
WdIn:
 sta.b <T1>
 lda.w {h(SS)},x
 sta.b <SP>
 stx.b <CO>
 lda.b <T1>
 clc
 adc.b [<OF>],y
 sta.b <SW>
 sta.b <CS>
 cpy.b <YS>
 beq WdI9
 dey
 dey
 lda.b [<YL>],y
 tax
 lda.w {h(HH)},x
 sta.b <T2>
 clc
 adc.b [<OF>],y
 sta.b <SD>
 lda.b [<FL>],y
 sec
 sbc.b <T2>
 bmi WdI1
 lda.b <T2>
 sec
 sbc.b [<TL>],y
 sta.b <MD>
 iny
 iny
 lda.b <T1>
 sec
 sbc.b [<TL>],y
 bra WdI2
WdI1:
 sta.b <MD>
 iny
 iny
 lda.b [<FL>],y
 sec
 sbc.b <T1>
WdI2:
 sta.b <MW>
{bis()}
WdI9:
{addr('CAP')}
 ldx.b <CO>
 lda.b <CS>
 bra WdStep
WdUp:
 lda.b <CAC>
 sta.b <CAP>
 lda.w {h(SS)},x
 sta.b <SP>
WdWet:
 iny
 iny
 cpy.b <YE>
 beq WdEw
 lda.b [<YL>],y
 tax
 lda.w {h(HH)},x
 cmp.b [<FL>],y
 bcs WdOut
 cmp.b [<TL>],y
 bcc WdOut
 clc
 adc.b [<OF>],y
WdStep:
 sta.b <PS>
{addr('CAC')}
 sec
 sbc.b <CAP>
 beq WdUp
 bcc WdUp
 asl a
 asl a
 xba
 and.w #$00ff
 sta.b <NN>
 lda.w {h(SS)},x
 sta.b <SC>
 ldx.b <NN>
 sty.b <YK>
 ldy.b <CAP>
 jmp (WdRT,x)
WdS3:
 ldy.b <YK>
 lda.b <CAC>
 sta.b <CAP>
 lda.b <SC>
 sta.b <SP>
 bra WdWet
WdEw:
 lda.b <PS>
 jsr WdBody
 ldy.b <YE>
 jmp WdNx
WdOut:
 sta.b <T1>
 clc
 adc.b [<OF>],y
 sta.b <SD>
 lda.b <PS>
 sta.b <SW>
 lda.b [<FL>],y
 sec
 sbc.b <T1>
 bmi WdO1
 lda.b <T1>
 sec
 sbc.b [<TL>],y
 sta.b <MD>
 dey
 dey
 lda.b [<YL>],y
 tax
 lda.w {h(HH)},x
 sec
 sbc.b [<TL>],y
 bra WdO2
WdO1:
 sta.b <MD>
 dey
 dey
 lda.b [<YL>],y
 tax
 lda.b [<FL>],y
 sec
 sbc.w {h(HH)},x
WdO2:
 iny
 iny
 sta.b <MW>
{bis()}
 sty.b <YK>
{addr('CAC')}
 sec
 sbc.b <CAP>
 beq WdO3
 bcc WdO3
 ldy.b <CAP>
 tax
WdO5:
 lda.w $0000,y
 and.w #$6060
 ora.b <SP>
 sta.w $0000,y
 tya
 clc
 adc.w #128
 tay
 cpy.b <CAC>
 bne WdO5
WdO3:
 lda.b <YK>
 cmp.b <MIDY>
 bcc WdO4
 lda.b <SW>
 jsr WdBody
WdO4:
 ldy.b <YK>
 jmp WdDn
""")
    for n in range(1,25):
        a(f"WdR{n}:")
        if n>2: D("lda.b <SP>\nclc\nadc.b <SC>\nlsr a\nand.w #$1f1f\nsta.b <SA>")
        for i in range(n): v="SC" if n==1 else ("SP","SC")[i] if n==2 else "SP" if i<n//3 else "SA" if i<n-n//3 else "SC"; D(f"lda.w {h(128*i)},y\nand.w #$6060\nora.b <{v}>\nsta.w {h(128*i)},y")
        a("jmp WdS3")
    D(f"""
WdLg:
 lda.b <SP>
 clc
 adc.b <SC>
 lsr a
 and.w #$1f1f
 sta.b <SA>
WdLh:
 lda.w $0000,y
 and.w #$6060
 ora.b <SA>
 sta.w $0000,y
 tya
 clc
 adc.w #128
 tay
 cpy.b <CAC>
 bcc WdLh
 jmp WdS3
WdRT:""")
    a("dw WdS3,"+",".join(f"WdR{n}" if n<25 else "WdLg" for n in range(1,96)))
    # from row A down to the bottom of the glass: wine behind the wall
    D(f"""
WdBody:
 cmp.w #0
 bpl WdBa
 lda.w #0
WdBa:
 and.w #$fff0
 ldx.b <COL>
 sta.w {h(FR)},x
 sta.b <PR>
 lda.w {h(BT)},x
 sec
 sbc.b <PR>
 beq WdBx
 bmi WdBx
 lsr a
 lsr a
 lsr a
 cmp.w #128
 bcc WdBd
 lda.w #126
WdBd:
 tax
 lda.b <PR>
 asl a
 asl a
 asl a
 adc.b <CVX>
 tay
 jmp (WdBT,x)
""")
    for r in range(62,-1,-1): a(f"WdBr{r}:\nlda.w {h(128*r)},y\nand.w #$6060\nora.w {h(0x2c00+128*r)},y\nsta.w {h(128*r)},y")
    a("WdBx:\nrts\nWdBT:"); a("dw WdBx,"+",".join(f"WdBr{r}" for r in range(63)))
    # ---- where the wine meets the near wall: a bright line, from every column to the next
    D(f"""
WdLine:
{mk(8)} ldx.w #0
WdN:
 lda.w {h(FR)},x
 cmp.w #1376
 bcs WdN9
 sta.b <T1>
 lda.w {h(FR+2)},x
 cpx.w #{2*W['ncol']-2}
 beq WdN1
 sec
 sbc.b <T1>
 beq WdN1
 bmi WdN2
 cmp.w #176
 bcc WdN3
WdN1:
 lda.w #16
WdN3:
 sta.b <NN>
 lda.b <T1>
 bra WdN4
WdN2:
 cmp.w #$ff50
 bcc WdN1
 eor.w #$ffff
 inc a
 sta.b <NN>
 lda.b <T1>
 clc
 adc.w #16
 sec
 sbc.b <NN>
WdN4:
 asl a
 asl a
 asl a
 clc
 adc.b $64
 adc.w #22
 stx.b <COL>
 adc.b <COL>
 tay
 lda.b <NN>
 lsr a
 lsr a
 lsr a
 tax
 jmp (WdNT,x)
WdNe:
 ldx.b <COL>
WdN9:
 inx
 inx
 cpx.w #{2*W['ncol']}
 bne WdN
 jmp WdDrops
WdNT:
""")
    a("dw WdNe,"+",".join(f"WdNq{r}" for r in range(12)))
    for r in range(11,-1,-1): a(f"WdNq{r}:\nlda.w {h(128*r)},y\nand.w #$6060\nora.w #$1e1e\nsta.w {h(128*r)},y")
    a("jmp WdNe")
    # ---- drops in the air: small discs at their true place, written over the glass; remembered, to wipe them from this half of the memory next time
    f=lambda o:h(DR+o)
    D(f"""
WdDrops:
{mk(9)} stz.b <COL>
WdD1:
 ldy.b <COL>
 lda.w {f(14)},y
 bne WdD2
 jmp WdD8
WdD2:
 lda.w {f(0)},y
 ldx.b <KP>
 jsr WdMul
 sta.b <T1>
 lda.w {f(4)},y
 ldx.b <KQ>
 jsr WdMul
 eor.w #$ffff
 sec
 adc.b <T1>
 clc
 adc.w #1024+8
 lsr a
 lsr a
 lsr a
 lsr a
 cmp.w #5
 bcs WdDa
 jmp WdD8
WdDa:
 cmp.w #122
 bcc WdDb
 jmp WdD8
WdDb:
 sta.b <T2>
 lda.w {f(0)},y
 ldx.b <KQ>
 jsr WdMul
 sta.b <T1>
 lda.w {f(4)},y
 ldx.b <KP>
 jsr WdMul
 clc
 adc.b <T1>
 ldx.b <KS>
 jsr WdMul
 sta.b <T1>
 lda.w {f(2)},y
 ldx.b <KC>
 jsr WdMul
 sec
 sbc.b <T1>
 clc
 adc.w #{47*16+8}
 bpl WdDc
 jmp WdD8
WdDc:
 lsr a
 lsr a
 lsr a
 lsr a
 cmp.w #4
 bcs WdDd
 jmp WdD8
WdDd:
 cmp.w #83
 bcc WdDe
 jmp WdD8
WdDe:
 sec
 sbc.w #3
 xba
 lsr a
 clc
 adc.b <T2>
 sec
 sbc.w #3
 clc
 adc.b $64
 tax
 lda.b <COL>
 lsr a
 lsr a
 lsr a
 ora.b $65-1
 and.w #$801f
 bpl WdD4
 ora.w #$0020
WdD4:
 and.w #$003f
 phy
 tay
 txa
 sta.w {h(DOLD)},y
 ply
 lda.w {f(12)},y
 bne WdDs
""")
    def disc(rows):
        col=dict(d=14,m=20,h=28); a("sep #$20")
        for ch in "dmh":
            a(f"lda.b #{col[ch]}")
            for r,s_ in enumerate(rows):
                for c,q in enumerate(s_):
                    if q==ch: a(f"sta.w {h(128*r+c)},x")
        a("rep #$20")
    disc(["..ddd..",".dmmmd.","dmhmmmd","dmmmmmd","dmmmmmd",".dmmmd.","..ddd.."]); a("jmp WdD8\nWdDs:"); disc([".......","..ddd..",".dmhmd.",".dmmmd.",".dmmmd.","..ddd.."])
    D(f"WdD8:\nlda.b <COL>\nclc\nadc.w #16\nsta.b <COL>\ncmp.w #{16*ND}\nbeq WdD9\njmp WdD1\nWdD9:\nrtl")
    # signed A times X/256. X from -255 to 255
    D("""
WdMul:
 sty.b <YS>
 stz.b <SC>
 cpx.w #$8000
 bcc WdM1
 inc.b <SC>
 pha
 txa
 eor.w #$ffff
 inc a
 tax
 pla
WdM1:
 cmp.w #$8000
 bcc WdM2
 eor.w #$ffff
 inc a
 inc.b <SC>
WdM2:
 sta.b <SA>
 stx.b <SP>
 sei
 sep #$20
 lda.b <SP>
 sta.l $004202
 lda.b <SA>
 sta.l $004203
 rep #$20
 nop
 nop
 lda.l $004216
 xba
 and.w #$00ff
 sta.b <SP>
 sep #$20
 lda.b <SA>+1
 sta.l $004203
 rep #$20
 lda.b <SP>
 clc
 nop
 adc.l $004216
 cli
 tax
 lda.b <SC>
 lsr a
 txa
 bcc WdM3
 eor.w #$ffff
 inc a
WdM3:
 ldy.b <YS>
 rts
""")
    D(f"""
WdWipe:
 lda.b $64
 and.w #$8000
 beq WdZ0
 lda.w #$0020
WdZ0:
 sta.b <T1>
 clc
 adc.w #32
 sta.b <T2>
 ldx.b <T1>
WdZ1:
 stx.b <T1>
 lda.w {h(DOLD)},x
 beq WdZ2
 stz.w {h(DOLD)},x
 tax
""")
    for r in range(7): a(f"stz.w {h(128*r)},x\nstz.w {h(128*r+2)},x\nstz.w {h(128*r+4)},x\nstz.w {h(128*r+5)},x")
    D("""
WdZ2:
 ldx.b <T1>
 inx
 inx
 cpx.b <T2>
 bne WdZ1
 rts
WdCopy:
 jsr WdWipe
 sep #$20
 lda.b #$01
 sta.l $002183
 ldx.w #$8000
 lda.b #$00
 sta.l $004310
 lda.b #$80
 sta.l $004311
 lda.b <EIP>+2
 sta.l $004314
 rep #$20
 lda.b <EIP>
 sta.l $004312
 lda.b $64
 clc
 adc.w #22
 ldy.w #88
WdE1:
 sta.l $002181
 tax
 lda.w #84
 sta.l $004315
 sep #$20
 lda.b #$02
 sta.l $00420b
 rep #$20
 txa
 clc
 adc.w #128
 dey
 bne WdE1
 rts
""".replace("@SURF@",h(SURF)).replace("@BT@",h(BT)).replace("@NB@",str(2*W['ncol'])))
    return a.text()

def camera():     # before the surface: which view, its tables
    a=A(30000); D=D_(a); D("WdCamera:\nlda.b <PIC>\nasl a\ntax\nlda.l WdCam,x\nsta.b <CAM>\ntax")
    for i,(p,n) in enumerate((("YL",0),("OF",3),("FL",6),("TL",9),("SRF",12),("EIP",15),("BTP",18))): D(f"lda.l WdCT+{n},x\nsta.b <{p}>\nlda.l WdCT+{n+1},x\nsta.b <{p}>+1")
    D(f"lda.l WdCT+21,x\nsta.w {h(CTW)}\nlda.l WdCT+23,x\nsta.w {h(CCW)}\nlda.l WdCT+25,x\nsta.b <KP>\nlda.l WdCT+27,x\nsta.b <KQ>\nlda.l WdCT+29,x\nsta.b <KS>\nlda.l WdCT+31,x\nsta.b <KC>\ninc.b <PIC>")
    # the light for every slope and the bottom of the glass: only when the camera has moved
    D(f"""
 lda.b <CAM>
 inc a
 cmp.w {h(LCM)}
 bne WdNew
 rtl
WdNew:
 sta.w {h(LCM)}
 sep #$20
 lda.b #$01
 sta.l $002183
 ldx.w #$8000
 lda.b #$00
 sta.l $004310
 lda.b #$80
 sta.l $004311
 rep #$20
 lda.b <SRF>
 sta.l $004312
 lda.w #{h(SURF)}
 sta.l $002181
 lda.w #2048
 sta.l $004315
 sep #$20
 lda.b <SRF>+2
 sta.l $004314
 lda.b #$02
 sta.l $00420b
 rep #$20
 lda.b <BTP>
 sta.l $004312
 lda.w #{h(BT)}
 sta.l $002181
 lda.w #{84}
 sta.l $004315
 sep #$20
 lda.b <BTP>+2
 sta.l $004314
 lda.b #$02
 sta.l $00420b
 rep #$20
 rtl""")
    return a.text()
RIM=[(k,i) for k in range(N) for i in range(N) if INS[k,i] and not all(0<=k+q<N and 0<=i+w<N and INS[k+q,i+w] for q,w in((1,0),(-1,0),(0,1),(0,-1)))]
def spray():      # where the wine shoots up the wall, drops fly on with its speed; they fall back under gravity and the hand's push
    a=A(40000); D=D_(a); asr_="cmp.w #$8000\nror a"; f=lambda o:h(DR+o)      # x y z u v w size alive
    D(f"""
WdSpray:
 lda.b <PIC>
 asl a
 asl a
 tax
 lda.l WineDa,x
 sta.b <T1>
 lda.l WineDa+2,x
 sta.b <T2>
 ldx.w #0
WsF:
 lda.w {f(14)},x
 bne WsG
 jmp WsN
WsG:
 lda.w {f(6)},x
 clc
 adc.b <T1>
 sta.w {f(6)},x
 clc
 adc.w {f(0)},x
 sta.w {f(0)},x
 clc
 adc.w #{40*16+64}
 cmp.w #{11*128}
 bcs WsO
 asl a
 xba
 and.w #$00ff
 asl a
 sta.b <SP>
 lda.w {f(10)},x
 clc
 adc.b <T2>
 sta.w {f(10)},x
 clc
 adc.w {f(4)},x
 sta.w {f(4)},x
 clc
 adc.w #{40*16+64}
 cmp.w #{11*128}
 bcs WsO
 asl a
 xba
 and.w #$00ff
 phx
 asl a
 tax
 lda.l WsM,x
 clc
 adc.b <SP>
 tay
 tax
 lda.l WsIn,x
 plx
 cmp.w #0
 beq WsO
 lda.w {h(LE)},y
 lsr a
 sta.b <SP>
 lda.w {f(8)},x
 clc
 adc.w #55
 sta.w {f(8)},x
 clc
 adc.w {f(2)},x
 sta.w {f(2)},x
 clc
 adc.b <SP>
 cmp.w #{LB//2}
 bmi WsN
 stz.w {f(14)},x
 bra WsN
WsO:
 lda.w {f(8)},x
 clc
 adc.w #55
 sta.w {f(8)},x
 clc
 adc.w {f(2)},x
 sta.w {f(2)},x
 cmp.w #{45*16}
 bpl WsK
 cmp.w #{-31*16&65535}
 bmi WsN
 lda.w {f(0)},x
 sec
 sbc.w {f(6)},x
 sta.w {f(0)},x
 lda.w {f(4)},x
 sec
 sbc.w {f(10)},x
 sta.w {f(4)},x
 lda.w {f(6)},x
 {asr_}
 eor.w #$ffff
 inc a
 sta.w {f(6)},x
 lda.w {f(10)},x
 {asr_}
 eor.w #$ffff
 inc a
 sta.w {f(10)},x
 bra WsN
WsK:
 stz.w {f(14)},x
WsN:
 txa
 clc
 adc.w #16
 tax
 cmp.w #{16*ND}
 bcs WsE
 jmp WsF
WsE:
 ldx.w #0
WsR:
 lda.l WsRim,x
 tay
 lda.w {h(LE)},y
 pha
 sec
 sbc.w {h(LP)},y
 sta.b <SP>
 pla
 sta.w {h(LP)},y
 cmp.w #{LB+9*32}
 bcc WsS
 lda.b <SP>
 bmi WsS
 cmp.w #235
 bcc WsS
 jsr WsNew
WsS:
 txa
 clc
 adc.w #10
 tax
 cmp.w #{10*len(RIM)}
 bne WsR
 rtl
WsNew:
 lda.b <RND>
 inc a
 inc a
 and.w #$00fe
 sta.b <RND>
 phx
 tax
 lda.l WsRnd,x
 plx
 sta.b <SA>
 and.w #$0007
 cmp.w #3
 bcc WsU
 rts
WsU:
 ldy.w #0
WsV:
 lda.w {f(14)},y
 beq WsW
 tya
 clc
 adc.w #16
 tay
 cmp.w #{16*ND}
 bne WsV
 rts
WsW:
 inc a
 sta.w {f(14)},y
 lda.l WsRim+2,x
 sta.w {f(0)},y
 lda.l WsRim+4,x
 sta.w {f(4)},y
 lda.b <SP>
 cmp.w #700
 bcc WsX
 lda.w #700
WsX:
 lsr a
 sta.b <SP>
 lsr a
 lsr a
 sta.b <SC>
 lda.b <SA>
 lsr a
 lsr a
 lsr a
 sta.b <SA>
 and.w #$0003
 beq WsY
 lda.w #16
 clc
WsY:
 sta.w {f(12)},y
 lda.b <SA>
 lsr a
 lsr a
 sta.b <SA>
 and.w #$003f
 eor.w #$ffff
 sec
 sbc.b <SP>
 sta.w {f(8)},y
 lda.b <SA>
 and.w #$001f
 sec
 sbc.w #16
 clc
 adc.l WsRim+6,x
 sta.w {f(6)},y
 lda.b <SA>
 xba
 and.w #$001f
 sec
 sbc.w #16
 clc
 adc.l WsRim+8,x
 sta.w {f(10)},y
 lda.w {f(0)},y
 lda.w {h(LE)}
 phx
 lda.l WsRim,x
 tax
 lda.w {h(LE)},x
 plx
 lsr a
 eor.w #$ffff
 clc
 adc.w #{LB//2-16}
 sta.w {f(2)},y
 rts
""")
    a("WsM: dw "+",".join(str(2*N*k) for k in range(N))); a("WsIn: dw "+",".join(str(int(v)) for v in INS.ravel()))
    a("WsRim:"); [a("dw "+",".join(str(int(v)&65535) for v in(2*(k*N+i),GX[k,i]*.93*16,GZ[k,i]*.93*16,-GX[k,i]/RR[k,i]*12,-GZ[k,i]/RR[k,i]*12))) for k,i in RIM]
    a("WsRnd: dw "+",".join(str(int(v)) for v in np.random.default_rng(8).integers(0,65536,128)))
    return a.text()
