# writes the console code of the hair scene. bank $7F holds the picture and the lists, every lock has a direct page of its own in low memory
import re,numpy as np
from hair_model import NG,NN,NL,GA,GB,OFFS,A as T_
class A:
    def __init__(s,n=0): s.o=[]; s.n=n
    def __call__(s,t): s.o+=[" "+l.strip() if not l.strip().endswith(":") else l.strip() for l in t.strip("\n").split("\n")]
    def lab(s): s.n+=1; return f"Hq{s.n}"
    def text(s): return re.sub(r"\.l (Ha\w+?(?:[-+]\d+)?),x",r".l (\1)|$800000,x","\n".join(s.o))+"\n"      # tables in fast memory
h=lambda v:"$%04x"%(v&65535); d=lambda v:"$%02x"%v
PG=0x0800                                                        # one page for every lock:
X=lambda i,k:6*i+2*k; O=lambda i,k:0x24+6*(i-1)+2*k               # root and five points, then the places of last time
AA=lambda k:0x42+2*k; AB=lambda k:0x48+2*k; HS=lambda k:0x4e+2*k; U=lambda k:0x54+2*k; NW=lambda k:0x5a+2*k; DD=lambda k:0x60+2*k
Q,TT,M1,M2,LCO=0x66,0x68,0x6a,0x6c,0x6e
PX,PY,PZ,PL,NX,HB,SPH=0x0000,0x0200,0x0400,0x0600,0x0800,0x0a00,0x0a80   # bank $7F: points of all 25 locks on screen, their light, lists by depth, the balls hair cannot enter
V=dict(CAN=0x64,PIC=0xc0,ANI=0xc2,HDP=0xc4,HDO=0xc6,HDB=0xc8,BK=0xca,FR=0x70,DF=0x72,DA=0x74,LV=0x76,DLA=0x78,DLB=0x7a,CNT=0x7c,CNB=0x7e,WTX=0x80,SL=0x82,SS=0x84,MM=0x86,CC=0x88,L0=0x8a,ID=0x8c,VO=0x8e,T1=0x90,YY=0x92)
def E(a):
    def f(t):
        for w in sorted(V,key=len,reverse=True): t=t.replace("<"+w+">",d(V[w]))
        a(t)
    return f
C=lambda n:int(T_(n,1)[0])
def sim():       # one step for all locks, as in hair_sim.c; leaves the points on screen in PX, PY, PZ. X = numbers of this picture
    a=A(); cx,cy,xl,xr=C('CX'),C('CY'),C('XL'),C('XR'); grav,below=C('GRAV'),C('BELOW'); RB=T_('RB',4); R2=T_('R2',4)
    a(f"HairStep:\nphd\nldy.w #0\nlda.w #{PG}\nHsG:\ntcd\nphy")
    for k in range(3): a(f"lda.l HaAnim+{2*k},x\nsta.b {d(X(0,k))}")
    for k in range(3): a(f"lda.l HaAnim+{6+2*k},x\nsta.b {d(AA(k))}\nlda.l HaAnim+{12+2*k},x\nsta.b {d(AB(k))}")
    a("phx")
    def show(i):
        l=a.lab(); a(f"lda.b {d(X(i,0))}\nclc\nadc.w #{cx}\ncmp.w #{xl}\nbpl {l}\nlda.w #{xl}\n{l}:"); l=a.lab(); a(f"cmp.w #{xr+1}\nbmi {l}\nlda.w #{xr}\n{l}:\nsta.w {h(PX+2*i)},y\nlda.b {d(X(i,1))}\nclc\nadc.w #{cy}\nsta.w {h(PY+2*i)},y\nlda.b {d(X(i,2))}\nsta.w {h(PZ+2*i)},y")
    show(0)
    for i in range(1,NN+1):
        for k in range(3):
            a(f"lda.b {d(X(i,k))}\nsec\nsbc.b {d(O(i,k))}\nclc\nadc.w #4096\ntax\nlda.l HaDRG,x\nclc\nadc.b {d(X(i,k))}\nsec\nsbc.b {d(X(i-1,k))}\nclc\nadc.b {d(AA(k) if i==1 else HS(k))}"+(f"\nclc\nadc.b {d(AB(k))}" if i==2 else "")+(f"\nclc\nadc.w #{grav}" if k==1 else "")+f"\nsta.b {d(U(k))}\ntax\nlda.l HaSQ,x"+("\nsta.b "+d(Q) if k==0 else f"\nclc\nadc.b {d(Q)}"+(f"\nsta.b {d(Q)}" if k==1 else "")))
        a(f"jsr HsLen\nclc\nadc.b {d(LCO)}\ntax\nlda.l HaMT,x\nclc\nadc.w #2048\nsta.b {d(M1)}\nsec\nsbc.w #4096\nsta.b {d(M2)}")      # U is 4096 too big, so that it can index the squares
        for k in range(3): a(f"lda.b {d(U(k))}\nclc\nadc.b {d(M1)}\ntax\nlda.l HaF,x\nsta.b {d(TT)}\nlda.b {d(U(k))}\nsec\nsbc.b {d(M2)}\ntax\nlda.b {d(TT)}\nsec\nsbc.l HaF,x\nclc\nadc.b {d(X(i-1,k))}\nsta.b {d(NW(k))}")
        def ball(s,c):
            l=a.lab()
            for k in range(3): a(f"lda.b {d(NW(k))}\nsec\nsbc.w {h(SPH+6*c+2*k)}\nsta.b {d(DD(k))}\nclc\nadc.w #{RB[s]}\ncmp.w #{2*RB[s]}\nbcs {l}")
            a(f"ldx.w #{6*c}\njsr HsBall{s}\n{l}:")
        ball(0,0); l=a.lab(); a(f"lda.b {d(NW(1))}\nsec\nsbc.w #{below}\nbmi {l}"); ball(1,1); ball(2,2); ball(2,3); a(f"{l}:")
        for k in range(3): a(f"lda.b {d(X(i,k))}\nsta.b {d(O(i,k))}\nlda.b {d(NW(k))}\nsta.b {d(X(i,k))}"+(f"\nsec\nsbc.b {d(X(i-1,k))}\ncmp.w #$8000\nror a\nand.w #$fffe\nsta.b {d(HS(k))}" if i<NN else ""))
        show(i)
    a(f"pla\nclc\nadc.w #18\ntax\nply\ntya\nclc\nadc.w #12\ntay\ntdc\nclc\nadc.w #256\ncmp.w #{PG+256*NG}\nbeq HsE\njmp HsG\nHsE:\npld")
    # seven locks half way between two others
    for l in range(NG,NL):
        for i in range(NN+1):
            p,q,o=2*i+12*int(GA[l]),2*i+12*int(GB[l]),2*i+12*l
            for b in(PX,PY): a(f"lda.w {h(b+p)}\nclc\nadc.w {h(b+q)}\nlsr a\nand.w #$fffe\nsta.w {h(b+o)}")
            a(f"lda.w {h(PZ+p)}\nclc\nadc.w {h(PZ+q)}\ncmp.w #$8000\nror a\nand.w #$fffe\nsec\nsbc.w #20\nsta.w {h(PZ+o)}")
    a("rtl")
    a("HsLen:\ncmp.w #4096\nbcs HsL1\nlsr a\nlsr a\nand.w #$fffe\nrts\nHsL1:\nlsr a\nlsr a\nlsr a\nlsr a\nlsr a\nlsr a\nand.w #$fffe\nclc\nadc.w #1024\nrts")
    for s in range(3):
        l=a.lab(); a(f"HsBall{s}:\nphx")
        for k in range(3): a(f"lda.b {d(DD(k))}\nclc\nadc.w #4096\ntax\nlda.l HaSQ,x"+("\nsta.b "+d(TT) if k==0 else f"\nclc\nadc.b {d(TT)}"+(f"\nsta.b {d(TT)}" if k==1 else "")))
        a(f"cmp.w #{R2[s]}\nbcc {l}\nplx\nrts\n{l}:\njsr HsLen\ntax\nlda.l HaMT+{2048*(4+s)},x\nclc\nadc.w #6144\nsta.b {d(M1)}\nsec\nsbc.w #12288\nsta.b {d(M2)}")
        for k in range(3): a(f"lda.b {d(DD(k))}\nclc\nadc.b {d(M1)}\ntax\nlda.l HaF,x\nsta.b {d(TT)}\nlda.b {d(DD(k))}\nsec\nsbc.b {d(M2)}\ntax\nlda.b {d(TT)}\nsec\nsbc.l HaF,x\nsta.b {d(DD(k))}")
        a("plx")
        for k in range(3): a(f"lda.b {d(DD(k))}\nclc\nadc.w {h(SPH+2*k)},x\nsta.b {d(NW(k))}")
        a("rts")
    return a.text()
def light():     # the light of every point from the direction of its thread, and its depth; then every piece goes on the list of its depth
    a=A(5000); node=T_('NODE',8); BK=C('BACK')&65535; root=C('ROOT'); a(f"HairLight:\nldy.w #0\nHlG:\ncpy.w #{12*NG}\nbcc HlG1\nlda.w {h(PZ+4)},y\nsec\nsbc.w #{BK}\nbpl HlG1\njmp HlN\nHlG1:")
    for i in range(NN+1):
        p,q=max(i-1,0),min(i+1,NN); e=i in(0,NN); l,m,n=a.lab(),a.lab(),a.lab()
        f=lambda b:f"lda.w {h(b+2*q)},y\nsec\nsbc.w {h(b+2*p)},y"+("\nasl a" if e else "")+"\nclc\nadc.w #2048\ntax"
        a(f(PX)+f"\nlda.l HaTX,x\nsta.b {d(V['T1'])}\n"+f(PY)+f"\nlda.l HaTY,x\nora.b {d(V['T1'])}\ntax\nlda.w {h(PZ+2*q)},y\nsec\nsbc.w {h(PZ+2*p)},y\nbpl {l}\ntxa\nora.w #2048\ntax\n{l}:\nlda.l HaLM,x"+(f"\nclc\nadc.w #{root}\nlsr a" if i==0 else "")+f"\nsta.b {d(V['T1'])}\nlda.w {h(PZ+2*i)},y\nclc\nadc.w #2048\nlsr a\nlsr a\nlsr a\nand.w #$fffe\ntax\nlda.l HaZK,x\nclc\nadc.b {d(V['T1'])}\nclc\nadc.w #{node[i]}\nbpl {m}\nlda.w #0\n{m}:\ncmp.w #64\nbcc {n}\nlda.w #63\n{n}:\nsta.w {h(PL+2*i)},y")
    a(f"HlN:\ntya\nclc\nadc.w #12\ntay\ncmp.w #{12*NL}\nbeq HlE\njmp HlG\nHlE:\nldx.w #126\nlda.w #$ffff\nHlC:\nsta.w {h(HB)},x\ndex\ndex\nbpl HlC\nldy.w #0\nHlB:\ncpy.w #{12*NG}\nbcc HlB1\nlda.w {h(PZ+4)},y\nsec\nsbc.w #{BK}\nbmi HlM\nHlB1:")
    for i in range(NN): a(f"lda.w {h(PZ+2*i)},y\nclc\nadc.w {h(PZ+2*i+2)},y\nclc\nadc.w #4096\nasl a\nasl a\nxba\nand.w #$007e\ntax\nlda.w {h(HB)},x\nsta.w {h(NX+2*i)},y\ntya\n"+(f"clc\nadc.w #{2*i}\n" if i else "")+f"sta.w {h(HB)},x")
    a(f"HlM:\ntya\nclc\nadc.w #12\ntay\ncmp.w #{12*NL}\nbeq HlB9\njmp HlB\nHlB9:\nrtl"); return a.text()
def paint():     # from the back to the front
    a=A(10000); D=E(a); zh=C('ZH'); WD=T_('WD',NN,2,16); PT=T_('PT',2,4,20,20)
    D(f"""
HairPaint:
 lda.b <CAN>
 sec
 sbc.w #4096
 sta.b <CC>
 ldx.w #0
HpB:
 cpx.w #{2*zh}
 bne HpC
 phx
 jsr HpHead
 plx
HpC:
 lda.w {h(HB)},x
 bmi HpN
 phx
HpP:
 sta.b <ID>
 tax
 lda.l HaVO,x
 sta.b <VO>
 lda.l HaVV,x
 sta.b <BK>
 txy
 lda.w {h(PY+2)},y
 sec
 sbc.w {h(PY)},y
 sta.b <MM>
 lda.w {h(PX+2)},y
 sec
 sbc.w {h(PX)},y
 sta.b <SS>
 bpl HpP1
 eor.w #$ffff
 inc a
HpP1:
 sta.b <T1>
 lda.b <MM>
 bpl HpP2
 eor.w #$ffff
 inc a
HpP2:
 cmp.b <T1>
 bcc HpLie
 lda.b <MM>
 bmi HpUR
 jmp HpUF
HpUR:
 jmp HpUB
HpLie:
 lda.b <SS>
 bmi HpLR
 jmp HpLF
HpLR:
 jmp HpLB
HpBack:
 ldx.b <ID>
 lda.w {h(NX)},x
 bpl HpP
 plx
HpN:
 inx
 inx
 cpx.w #128
 bne HpB
 rtl
""")
    for lie in(0,1):
        for rev in(0,1):
            a({(0,0):"HpUF:",(0,1):"HpUB:",(1,0):"HpLF:",(1,1):"HpLB:"}[lie,rev]); s,e=(2,0) if rev else (0,2); P1,P2=(PX,PY) if lie else (PY,PX); neg="\neor.w #$ffff\ninc a"
            l0,l1,l2,l3,l4,l5=[a.lab() for _ in range(6)]; ms,ss_=("<SS>","<MM>") if lie else ("<MM>","<SS>")
            # M > 0: along, S: across, both from the start of the piece
            D(f"lda.b {ms}"+(neg if rev else "")+f"\nsta.b <T1>\ncmp.w #2\nbcc {l0}\ntax\nlda.b {ss_}"+(neg if rev else "")+f"\nbeq {l1}\nbmi {l2}\nstx.b <YY>\ntax\nlda.l HaLOG,x\nldx.b <YY>\nsec\nsbc.l HaLOG,x\nclc\nadc.w #2046\ntax\nlda.l HaEXP,x\nsta.b <SL>\nbra {l3}\n{l2}:\neor.w #$ffff\ninc a\nstx.b <YY>\ntax\nlda.l HaLOG,x\nldx.b <YY>\nsec\nsbc.l HaLOG,x\nclc\nadc.w #2046\ntax\nlda.l HaEXP,x\npha\neor.w #$ffff\ninc a\nsta.b <SL>\npla\nbra {l3}\n{l0}:\nlda.w #0\n{l1}:\nstz.b <SL>\n{l3}:")
            # width: from the slant and the place along the lock
            D(f"lsr a\nand.w #$00f0\nora.b <VO>\nclc\nadc.w #{(2*lie+rev)*1280}\nsta.b <WTX>")
            D(f"lda.w {h(P1+e)},y\nlsr a\nlsr a\nlsr a\nlsr a\nlsr a\nsta.b <T1>\nlda.w {h(P1+s)},y\nlsr a\nlsr a\nlsr a\nlsr a\nlsr a\nsta.b <YY>\neor.w #$ffff\nsec\nadc.b <T1>"+("\nlsr a" if lie else "")+"\ninc a\nsta.b <CNB>")
            D(("xba" if lie else "asl a\ntax\nlda.l HaU,x")+f"\nsta.b <T1>\nlda.w {h(PL+s)},y\nsta.b <L0>\nlda.w {h(PL+e)},y\nsec\nsbc.b <L0>\nclc\nadc.w #64\nasl a\nora.b <T1>\ntax\nlda.l HaKA-256,x\nsta.b <DLA>\nlda.l HaKB-256,x\nsta.b <DLB>\nlda.b <L0>\nxba\nora.b <L0>\nsta.b <LV>\nlda.b <CNB>\ninc a\nlsr a\nsta.b <CNT>\nlda.b <CNB>\nsec\nsbc.b <CNT>\nsta.b <CNB>")
            D(f"ldx.b <WTX>\nlda.w {h(P2+s)},y\nasl a\nasl a\nasl a\nsec\nsbc.l HaWT+2,x")
            if not lie: D(f"sta.b <T1>\nxba\nand.w #$ff00\nsta.b <FR>\nlda.w {h(PY+s)},y\nand.w #$ffe0\nasl a\nasl a\nsta.b <YY>\nlda.b <T1>\nxba\nand.w #$00ff\nclc\nadc.b <YY>\nclc\nadc.b <CC>\ntay\nlda.b <SL>\nxba\nand.w #$ff00\nsta.b <DF>\nlda.b <SL>\nbmi {l4}\nxba\nand.w #$00ff\nclc\nadc.w #128\nbra {l5}\n{l4}:\nxba\nora.w #$ff00\nclc\nadc.w #128\n{l5}:\nsta.b <DA>")
            else: D(f"sta.b <T1>\nxba\nand.w #$ff00\nsta.b <FR>\nlda.b <T1>\nand.w #$ff00\nlsr a\nclc\nadc.b <YY>\nclc\nadc.b <CC>\ntay\nlda.b <SL>\nasl a\nsta.b <SL>\nxba\nand.w #$ff00\nsta.b <DF>\nlda.b <SL>\nand.w #$ff00\ncmp.w #$8000\nror a\nclc\nadc.w #2\nsta.b <DA>")
            l6,l7=a.lab(),a.lab()
            D(f"lda.l HaWT,x\nstx.b <WTX>\nclc\nadc.b <BK>\ntax\njsr (HaP{lie},x)")
            D(f"lda.b <CNB>\nbeq {l6}\nsta.b <CNT>\nlda.b <DLB>\nsta.b <DLA>\nldx.b <WTX>\ntya\nclc\nadc.l HaWT+6,x\ntay\nlda.l HaWT+8,x\nbeq {l7}\nclc\nadc.b <FR>\nsta.b <FR>\nbcc {l7}\ntya\n"+("clc\nadc.w #128" if lie else "inc a")+f"\ntay\n{l7}:\nlda.l HaWT+4,x\nclc\nadc.b <BK>\ntax\njsr (HaP{lie},x)\n{l6}:\njmp HpBack")
    # bands: one row (or one pair of columns) after another, every dot a constant plus the light
    for lie in(0,1):
        a(f"HaP{lie}:"); a("dw "+",".join(f"HaP{lie}v{v}w{max(w,2)}" for v in range(4) for w in range(0,19)))
        for v in range(4):
            for w in range(2,19):
                a(f"HaP{lie}v{v}w{w}:"); D("ldx.b <CNT>"); l=a.lab(); a(f"{l}:\nclc"); p=[int(PT[lie,v,w,j])+OFFS for j in range(w)]
                if lie:
                    for j in range(w): D(f"lda.w #{h(p[j]*257)}\nadc.b <LV>\nsta.w {h(128*j)},y")
                    m=a.lab(); D(f"lda.b <FR>\nadc.b <DF>\nsta.b <FR>\ntya\nbcc {m}\nadc.w #127\n{m}:\nadc.b <DA>\ntay\nlda.b <LV>\nclc\nadc.b <DLA>\nsta.b <LV>\ndex\nbeq {m}x\njmp {l}\n{m}x:\nrts")
                else:            # two rows a round, the light moves on after the second; an odd band starts in the middle
                    row="\n".join(f"lda.w #{h(p[j]|p[j+1]<<8)}\nadc.b <LV>\nsta.w {h(j)},y" for j in list(range(0,w-1,2))+([w-2] if w%2 else [])); on="\nlda.b <FR>\nadc.b <DF>\nsta.b <FR>\ntya\nadc.b <DA>\ntay"; m=a.lab(); a.o.pop(); a.o.pop()
                    D(f"txa\nlsr a\ntax\nbcc {l}\ninx\nclc\nbra {m}\n{l}:\nclc\n{row}{on}\n{m}:\n{row}{on}\nlda.b <LV>\nclc\nadc.b <DLA>\nsta.b <LV>\ndex\nbne {l}\nrts")
    D(f"""
HpHead:
 lda.b <CAN>
 clc
 adc.b <HDO>
 sta.b <T1>
 sep #$20
 lda.b #$01
 sta.l $002183
 lda.b #$00
 sta.l $004310
 lda.b #$80
 sta.l $004311
 lda.b <HDB>
 sta.l $004314
 pha
 plb
 rep #$20
 ldy.b <HDP>
 lda.w $0000,y
 sta.l $004312
 iny
 iny
HpH1:
 lda.w $0002,y
 beq HpH2
 sta.l $004315
 lda.w $0000,y
 clc
 adc.b <T1>
 sta.l $002181
 sep #$20
 lda.b #$02
 sta.l $00420b
 rep #$20
 iny
 iny
 iny
 iny
 bra HpH1
HpH2:
 pea $7f7f
 plb
 plb
 rts
""")
    return a.text()
