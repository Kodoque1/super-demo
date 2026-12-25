# writes the 65816 code of the flat man: one physics step (120 a second), the controller (30 a second) and the balls. every number comes from man_sim.c, which computes exactly the same thing.
# two direct pages, $0800 and $0900, take turns: each holds the places of one step; the new places grow where the oldest were (2 * now - before - gravity).
SA=[0,1,0,3,4,0,6,7,1,9,1,11]; SB=list(range(1,13)); LN=[24,12,19,19,9,19,19,9,13,12,13,12]; RAD=[1536,1536,1280,896,1024,384,896,1024,384,512,512,512,512]; RS=[0,2,2,1,1,2,1,1,3,1,3,1]
JA=[0,2,3,0,5,6,0,0,8,0,10]; JB=[2,3,4,5,6,7,1,8,9,10,11]; JT=[0,1,2,0,1,2,3,4,5,4,5]; LL=[24,19,13,12,9]; LCL=[0,3,1,1,4,1,1,4,2,3,2,3]; KT=[0,1,2,3,4,2,3,4,5,6,5,6]
TP,DOM,OM0,LA,TH,TG,OTH,R1,R2,R3,NX,NY,D2,T2,M,MY=0x34,0x4c,0x62,0x64,0x7c,0x94,0xaa,0xac,0xae,0xb0,0xb2,0xb4,0xb6,0xb8,0xba,0xbc
BXY,BON,PH,LIMP=0xc0,0xcc,0xd2,0xe8
NB,DB=300,1900     # what keeps the table indices positive
GR=8
h=lambda v:f"${v:02x}"
def step(T,balls=3):      # T: addresses of the tables
    o=[]; e=o.append; X=lambda i:h(4*i); Y=lambda i:h(4*i+2)
    e("ManStep:"); e(f" ldx.b {h(OTH)}")
    for i in range(13): e(f" lda.b {X(i)},x\n asl\n sec\n sbc.b {X(i)}\n sta.b {X(i)}\n lda.b {Y(i)},x\n asl\n sec\n sbc.b {Y(i)}\n sec\n sbc.w #{GR}\n sta.b {Y(i)}")
    def idx(a,b): e(f" lda.b {X(b)}\n sec\n sbc.b {X(a)}\n lsr\n lsr\n and.w #$0ffe\n tax\n lda.b {Y(b)}\n sec\n sbc.b {Y(a)}\n lsr\n lsr\n and.w #$0ffe\n tay")
    def angle(k,to,l):
        c=LCL[k]; lim=LL[c]*23*2; idx(SA[k],SB[k]); e(f" cpx.w #{lim}\n bcc .s{l}\n cpx.w #{4096-lim}\n bcs .s{l}\n lda.w ${T['TH'][c]:04x},y\n clc\n adc.w #$4000\n cpx.w #$0800\n bcc .d{l}\n eor.w #$ffff\n inc\n bra .d{l}\n.s{l} lda.w ${T['TH'][c]:04x},x\n cpy.w #$0800\n bcs .d{l}\n eor.w #$7fff\n inc\n.d{l} sta.b {h(to+2*k)}")
    e("; ---- where every stick points"); 
    for k in range(12): angle(k,TP,f"a{k}")
    e("; ---- joints: bend, and how it changed"); e(f" ldx.b {h(OTH)}\n lda.b {h(TP)}\n sec\n sbc.b {h(TH)},x\n sta.b {h(OM0)}")
    for j in range(11): e(f" lda.b {h(TP+2*JB[j])}\n sec\n sbc.b {h(TP+2*JA[j])}\n sta.b {h(PH+2*j)}\n sec\n sbc.b {h(TH+2*JB[j])},x\n clc\n adc.b {h(TH+2*JA[j])},x\n sta.b {h(DOM+2*j)}")
    e(f" lda.b {h(LIMP)}\n beq .awake")
    for j in range(11): e(f" lda.b {h(PH+2*j)}\n sta.b {h(TG+2*j)}")
    e(".awake"); e(" lda.w #768"); 
    for k in range(12): e(f" sta.b {h(LA+2*k)}")
    for j in range(11):
        A,B=JA[j],JB[j]
        e(f" lda.b {h(PH+2*j)}\n sec\n sbc.b {h(TG+2*j)}\n clc\n adc.w #16000\n cmp.w #32001\n bcc .e{j}\n cmp.w #48768\n lda.w #32000\n bcc .e{j}\n lda.w #0\n.e{j} sta.b {h(M)}\n lda.b {h(DOM+2*j)}\n clc\n adc.w #2000\n cmp.w #4001\n bcc .w{j}\n cmp.w #34768\n lda.w #4000\n bcc .w{j}\n lda.w #0\n.w{j} asl\n asl\n asl\n adc.b {h(M)}\n lsr\n lsr\n lsr\n lsr\n lsr\n and.w #$07fe\n tax\n lda.l ${T['DT'][JT[j]]+24:06x},x")
        if j in(1,4): e(f" sta.b {h(MY)}\n lda.b {h(PH+2*j)}\n sec\n sbc.w #313\n bmi .l{j}\n lsr\n lsr\n lsr\n lsr\n lsr\n cmp.w #41\n bcc .m{j}\n lda.w #40\n.m{j} asl\n sta.b {h(M)}\n lda.b {h(MY)}\n sec\n sbc.b {h(M)}\n sta.b {h(MY)}\n.l{j} lda.b {h(MY)}")
        elif j in(8,10): e(f" sta.b {h(MY)}\n lda.w #{-522&65535}\n sec\n sbc.b {h(PH+2*j)}\n bmi .l{j}\n lsr\n lsr\n lsr\n lsr\n lsr\n cmp.w #41\n bcc .m{j}\n lda.w #40\n.m{j} asl\n clc\n adc.b {h(MY)}\n sta.b {h(MY)}\n.l{j} lda.b {h(MY)}")
        else: e(f" sta.b {h(MY)}")
        e(f" clc\n adc.b {h(LA+2*B)}\n sta.b {h(LA+2*B)}\n lda.b {h(LA+2*A)}\n sec\n sbc.b {h(MY)}\n sta.b {h(LA+2*A)}")
    S1=T['S']-DB-NB; S2=T['S']-DB+NB+1
    def prod(d,n,neg=False):      # A = d * n / 128 (or minus that)
        e(f" lda.b {h(d)}\n clc\n adc.b {h(n)}\n tax\n lda.b {h(d)}\n sbc.b {h(n)}\n tay"); e(f" lda.w ${S2&65535:04x},y\n sbc.w ${S1&65535:04x},x" if neg else f" lda.w ${S1&65535:04x},x\n sbc.w ${S2&65535:04x},y")
    def apply(k,a,b):
        r=RS[k]; e(f" sta.b {h(M)}")
        if r==0: e(f" clc\n adc.b {h(R1)}\n cmp.w #$8000\n ror\n clc\n adc.b {a}\n sta.b {a}\n lda.b {h(M)}\n clc\n adc.b {h(R3)}\n"+" cmp.w #$8000\n ror\n"*3+f" clc\n adc.b {a}\n sta.b {a}")
        else: e(f" clc\n adc.b {h((R1,R2,R3)[r-1])}\n"+" cmp.w #$8000\n ror\n"*r+f" clc\n adc.b {a}\n sta.b {a}")
        e(f" lda.b {b}\n sec\n sbc.b {h(M)}\n sta.b {b}")
    def normal(c): e(f" lda.w ${T['NN'][c]:04x},x\n sta.b {h(NX)}\n lda.w ${T['NN'][c]:04x},y\n sta.b {h(NY)}")
    def stick(k,tor):
        c,t=LCL[k],KT[k]; idx(SA[k],SB[k]); normal(c); e(f" lda.w ${T['SQ']:04x},x\n clc\n adc.w ${T['SQ']:04x},y\n clc\n adc.w #{(32768-LL[c]*LL[c]*64)&65535}\n lsr\n lsr\n lsr\n lsr\n lsr\n and.w #$07fe\n tax\n lda.l ${T['EE'][t]:06x},x\n sta.b {h(D2)}")
        if tor: e(f" ldx.b {h(LA+2*k)}\n lda.l ${T['TT'][t]:06x},x\n sta.b {h(T2)}")
        prod(D2,NY)
        if tor: e(f" sta.b {h(MY)}"); prod(T2,NX,True); e(f" clc\n adc.b {h(MY)}")
        apply(k,Y(SA[k]),Y(SB[k])); prod(D2,NX)
        if tor: e(f" sta.b {h(MY)}"); prod(T2,NY); e(f" clc\n adc.b {h(MY)}")
        apply(k,X(SA[k]),X(SB[k]))
    for k in range(12): e(f"; ---- stick {k}: muscles turn it, then back to its length"); stick(k,True)
    e("; ---- the floor")
    for i in range(13): e(f" lda.b {Y(i)}\n sec\n sbc.w #{RAD[i]}\n bpl .f{i}\n ldx.w #{4*i}\n ldy.w #{RAD[i]}\n jsr ManFloor\n.f{i}")
    e("; ---- the legs once more, from the ground up")
    for k in(3,2,6,5): stick(k,False)
    e("; ---- balls")
    for b in range(balls): e(f" lda.b {h(BON+2*b)}\n beq .b{b}\n ldx.w #{4*b}\n jsr ManBall\n.b{b}")
    for k in range(12): angle(k,TH,f"b{k}")
    e(" rts")
    # touching the floor: A = how deep, below zero. X = point, Y = its radius
    e(f"ManFloor:\n eor.w #$ffff\n inc\n sta.b {h(M)}\n lsr\n lsr\n lsr\n lsr\n eor.w #$ffff\n sec\n adc.b {h(M)}\n sta.b {h(MY)}\n tya\n sta.b $02,x\n lda.b $00,x\n sta.b {h(T2)}\n stx.b {h(D2)}\n txa\n clc\n adc.b {h(OTH)}\n tax\n lda.b {h(T2)}\n sec\n sbc.b $00,x\n ldx.b {h(D2)}\n cmp.w #$8000\n bcs .n\n cmp.b {h(MY)}\n bcc .g\n lda.b {h(MY)}\n bra .g\n.n eor.w #$ffff\n inc\n cmp.b {h(MY)}\n bcc .m\n lda.b {h(MY)}\n.m eor.w #$ffff\n inc\n.g sta.b {h(T2)}\n lda.b $00,x\n sec\n sbc.b {h(T2)}\n sta.b $00,x\n rts")
    # ---- a ball: X = 4 * which. it flies, meets trunk, head, thighs, shins; both sides move by their weights
    bx,by,rr,sd,al,wi,c0,c1,c2,px,ke,ps=(0x34+2*i for i in range(12))
    e(f"ManBall:\n stx.b {h(px)}\n txa\n lsr\n tax\n lda.b {h(BON)},x\n sta.b {h(ke)}\n tax\n lda.l ${T['BR']:06x}-2,x\n sta.b {h(rr)}")
    for q,d in((0,bx),(2,by)): e(f" lda.b {h(px)}\n clc\n adc.b {h(OTH)}\n tax\n lda.b {h(BXY+q)},x\n asl\n ldx.b {h(px)}\n sec\n sbc.b {h(BXY+q)},x"+(f"\n sec\n sbc.w #{GR}" if q else "")+f"\n sta.b {h(d)}")
    asr4=" cmp.w #$8000\n ror\n"*4; BS=[0,1,2,5,3,6]; SR=[88,88,72,72,56,56]; EX=[8,72,8,8,8,8]
    for j,k in enumerate(BS):
        A,B=SA[k],SB[k]; c=LCL[k]; L=LN[k]*16; U,V=D2,T2
        e(f"; ---- ball against stick {k}\n lda.b {h(bx)}\n sec\n sbc.b {X(A)}\n clc\n adc.w #9600\n cmp.w #19200\n bcc .v{j}\n jmp .n{j}\n.v{j} sbc.w #9599\n{asr4} asl\n clc\n adc.w #{DB}\n sta.b {h(U)}\n lda.b {h(by)}\n sec\n sbc.b {Y(A)}\n clc\n adc.w #9600\n cmp.w #19200\n bcc .u{j}\n jmp .n{j}\n.u{j} sbc.w #9599\n{asr4} asl\n clc\n adc.w #{DB}\n sta.b {h(V)}"); idx(A,B); normal(c)
        prod(U,NX); e(f" sta.b {h(al)}"); prod(V,NY); e(f" clc\n adc.b {h(al)}\n sta.b {h(al)}\n clc\n adc.w #{EX[j]}\n cmp.w #{L+2*EX[j]+1}\n bcc .t{j}\n jmp .n{j}\n.t{j}")
        prod(U,NY); e(f" sta.b {h(sd)}"); prod(V,NX,True); e(f" clc\n adc.b {h(sd)}\n sta.b {h(sd)}\n bpl .p{j}\n eor.w #$ffff\n inc\n.p{j} eor.w #$ffff\n sec\n adc.b {h(rr)}\n clc\n adc.w #{SR[j]}\n beq .q{j}\n bpl .h{j}\n.q{j} jmp .n{j}\n.h{j} cmp.w #256\n bcc .i{j}\n lda.w #255\n.i{j} sta.b {h(ps)}\n lda.b {h(al)}\n bpl .j{j}\n lda.w #0\n.j{j} cmp.w #{L}\n bcc .k{j}\n lda.w #{L-1}\n.k{j} lsr\n lsr\n lsr\n lsr\n lsr\n sta.b {h(wi)}\n asl\n adc.b {h(wi)}\n sta.b {h(wi)}\n ldx.b {h(ke)}\n lda.l ${T['BP']:06x}-2,x\n clc\n adc.w #{j*39}\n adc.b {h(wi)}\n tax")
        for z,cc in enumerate((c0,c1,c2)): e(f" lda.l ${T['BW']:06x}+{z},x\n and.w #$00ff\n xba\n ora.b {h(ps)}\n sta.l $004202\n nop\n nop\n nop\n nop\n lda.l $004216\n lsr\n lsr\n lsr\n cmp.w #620\n bcc .c{j}{z}\n lda.w #620\n.c{j}{z} asl\n bit.b {h(sd)}\n bpl .s{j}{z}\n eor.w #$ffff\n inc\n.s{j}{z} clc\n adc.w #{DB}\n sta.b {h(cc)}")
        prod(c0,NY,True); e(f" clc\n adc.b {X(A)}\n sta.b {X(A)}"); prod(c0,NX); e(f" clc\n adc.b {Y(A)}\n sta.b {Y(A)}"); prod(c1,NY,True); e(f" clc\n adc.b {X(B)}\n sta.b {X(B)}"); prod(c1,NX); e(f" clc\n adc.b {Y(B)}\n sta.b {Y(B)}"); prod(c2,NY); e(f" clc\n adc.b {h(bx)}\n sta.b {h(bx)}"); prod(c2,NX,True); e(f" clc\n adc.b {h(by)}\n sta.b {h(by)}")
        e(f" ldx.b {h(px)}\n lda.w #1\n sta.l $000af0,x\n.n{j}")
    e(f"; ---- ball against the floor\n lda.b {h(rr)}\n asl\n asl\n asl\n asl\n sta.b {h(rr)}\n lda.b {h(by)}\n sec\n sbc.b {h(rr)}\n bpl .ok\n lda.b {h(px)}\n clc\n adc.b {h(OTH)}\n tax\n lda.b {h(by)}\n sec\n sbc.b {h(BXY+2)},x\n cmp.w #$8000\n ror\n clc\n adc.b {h(rr)}\n sta.b {h(BXY+2)},x\n lda.b {h(rr)}\n sta.b {h(by)}\n.ok ldx.b {h(px)}\n lda.b {h(bx)}\n sta.b {h(BXY)},x\n lda.b {h(by)}\n sta.b {h(BXY+2)},x\n rts")
    return "\n".join(o)+"\n"
SH=[7,4,6,3,3]+[8]*6+[5]*6+[7,7]
def control(T,F=0x98):     # 19 bytes of what he feels, 8 sums of 19 products. entered with the page of his places as direct page, X = this step's row in the table
    o=[]; e=o.append; KP=0x0a00
    e(f"ManMind:\n stx.b $ea\n lda.b $00\n ldx.b {h(OTH)}\n sec\n sbc.b $00,x\n sta.b {h(M)}\n lda.b $02\n sec\n sbc.b $02,x\n sta.b {h(MY)}\n ldx.b $ea")
    for i in range(19):
        v=[f"lda.b {h(TH)}",f"lda.b {h(OM0)}","lda.b $02",f"lda.b {h(M)}",f"lda.b {h(MY)}"][i] if i<5 else f"lda.b {h(TH+2*JB[i-5])}\n sec\n sbc.b {h(TH+2*JA[i-5])}" if i<11 else f"lda.b {h(DOM+2*(i-11))}" if i<17 else f"lda.b {h(4*4 if i==17 else 4*7)}\n sec\n sbc.b $00"
        s=SH[i]; e(f" {v}\n sec\n sbc.l ${T['O']+2*i:06x},x")
        if s==8: e(" eor.w #$8000\n xba")
        else: e(f" clc\n adc.w #{128<<s}\n cmp.w #{(256<<s)&65535}\n bcc .o{i}\n cmp.w #{32768+(128<<s)}\n lda.w #{(256<<s)-1}\n bcc .o{i}\n lda.w #0\n.o{i}"+"".join("\n asl" for _ in range(8-s) if s>=5)+("\n xba" if s>=5 else "\n lsr"*s))
        e(f" sta.w ${KP+F+i:04x}")     # the byte above is written over by the next one
    for i in range(0,152,2): e(f" lda.l ${T['K']+i:06x},x\n sta.w ${KP+i:04x}")
    e(f" lda.w ${KP+F:04x}\n and.w #$00ff\n sta.w $0ac0")
    for i in range(1,19): e(f" lda.w ${KP+F+i:04x}\n and.w #$00ff\n clc\n adc.w $0ac0\n sta.w $0ac0")
    e("\n".join([" asl"]*7)+"\n sta.w $0ac0\n phd\n lda.w #$0a00\n tcd\n sep #$10")
    for z in range(8):
        e(f" ldy.b {h(F)}\n lda.w #0")
        for i in range(19): e(f" sty.w $4202\n ldx.b {h(z*19+i)}\n stx.w $4203\n"+(f" ldy.b {h(F+i+1)}\n" if i<18 else " bit.b $00\n")+" clc\n adc.w $4216")
        e(f" sec\n sbc.b $c0\n asl\n asl\n sta.b {h(0xc2+2*z)}")
    e(" rep #$10\n pld\n ldx.b $ea")
    AJ=[0,1,2,3,4,5,7,9]
    for j in range(11): e(f" lda.l ${T['G']+2*j:06x},x"+(f"\n clc\n adc.w ${0x0ac2+2*AJ.index(j):04x}" if j in AJ else "")+f"\n sta.w ${0x0800+TG+2*j:04x}\n sta.w ${0x0900+TG+2*j:04x}")
    e(" rts"); return "\n".join(o)+"\n"

# ---- from 13 points to 20 joints on the picture, and his shadow. direct page $0b00, table bank as data bank. x across, d towards us, y up, in 1/256 canvas dot
SHJ=[13,17,11,15,0,1,3,5,8,6,9]      # joints that cast a blob
def look(T,JOBS):     # JOBS: joint -> (point, sideways offset 0 or +-1..5)
    o=[]; e=o.append; PX,PD,YS,ZS,ZC=0x34,0x4e+8,0x7a,0x9c,0xb2; t0,t1,t2,t3,cc,sn,a2=(0xc8+2*i for i in range(7)); HX,HY=0xd8,0xe0; DB2=2048
    asr=lambda n:"\n".join([" cmp.w #$8000\n ror"]*n)
    e("ManLook:"); [e(f" lda.b {h(i)},x\n sta.b {h(i)}") for i in range(0,52,2)]; e(" lda.l $000061\n cli\n and.w #$00ff\n asl\n tax\n lda.l ManC|$800000,x\n asl\n clc\n adc.w #300\n sta.b %s\n txa\n clc\n adc.w #$0180\n and.w #$01ff\n tax\n lda.l ManC|$800000,x\n asl\n clc\n adc.w #300\n sta.b %s"%(h(cc),h(sn)))
    S1=T['S']-DB2-NB; S2=T['S']-DB2+NB+1
    def prod(n,neg=False): e(f" lda.b {h(a2)}\n clc\n adc.b {h(n)}\n tax\n lda.b {h(a2)}\n sbc.b {h(n)}\n tay\n "+(f"lda.w ${S2&65535:04x},y\n sbc.w ${S1&65535:04x},x" if neg else f"lda.w ${S1&65535:04x},x\n sbc.w ${S2&65535:04x},y")+"\n asl\n asl\n asl\n asl\n asl")
    # the head, still in his own plane: n from neck to crown
    e(f" lda.b $08\n sec\n sbc.b $04\n{asr(2)}\n sta.b {h(t0)}\n{asr(1)}\n sta.b {h(t1)}\n lda.b $0a\n sec\n sbc.b $06\n{asr(2)}\n sta.b {h(t2)}\n{asr(1)}\n sta.b {h(t3)}")
    e(f" {asr(1)}\n clc\n adc.b $08\n sec\n sbc.b {h(t0)}\n sta.b {h(HX)}\n lda.b {h(t1)}\n{asr(1)}\n eor.w #$ffff\n sec\n adc.b $0a\n sec\n sbc.b {h(t2)}\n sta.b {h(HY)}")                     # face: 3/4 n, 1/16 forward
    e(f" lda.b $08\n sec\n sbc.b {h(t0)}\n sec\n sbc.b {h(t1)}\n sec\n sbc.b {h(t2)}\n sta.b {h(HX+2)}\n lda.b $0a\n sec\n sbc.b {h(t2)}\n sec\n sbc.b {h(t3)}\n clc\n adc.b {h(t0)}\n sta.b {h(HY+2)}")      # hair, low at the back: 5/8 n, 1/4 back
    e(f" lda.b $08\n sec\n sbc.b {h(t1)}\n sec\n sbc.b {h(t3)}\n sta.b {h(HX+4)}\n lda.b $0a\n sec\n sbc.b {h(t3)}\n clc\n adc.b {h(t1)}\n sta.b {h(HY+4)}")      # hair, top: 7/8 n, 1/8 back
    e(f" stz.b {h(PX)}\n stz.b {h(PD)}")
    for p in [0,1]+list(range(3,16)):
        x,y=(4*p,4*p+2) if p<13 else (HX+2*(p-13),HY+2*(p-13))
        if p: 
            e(f" lda.b {h(x)}\n sec\n sbc.b $00\n eor.w #$8000\n lsr\n lsr\n lsr\n lsr\n and.w #$fffe\n sta.b {h(a2)}"); prod(cc); e(f" sta.b {h(PX+2*p)}"); prod(sn,True); e(f" sta.b {h(PD+2*p)}")
        e(f" lda.b {h(y)}\n lsr\n lsr\n lsr\n sta.b {h(t0)}\n lsr\n clc\n adc.b {h(t0)}\n eor.w #$ffff\n sec\n adc.b {h(y)}\n sta.b {h(YS+2*p)}")      # .8125
    # a sideways offset on screen and in depth
    e(f" stz.b {h(ZS)}\n stz.b {h(ZC)}")
    for i,z in enumerate((3.4,3.6,6.6,8.,8.5)):
        e(f" lda.w #{2*int(round(z*8))+DB2}\n sta.b {h(a2)}"); prod(sn); e(f" sta.b {h(ZS+4*i+2)}\n eor.w #$ffff\n inc\n sta.b {h(ZS+4*i+4)}"); prod(cc); e(f" sta.b {h(ZC+4*i+2)}\n eor.w #$ffff\n inc\n sta.b {h(ZC+4*i+4)}")
    # chest and shoulders lie on the trunk
    def part(k,sh):      # value at 1-1/2^sh of the way from hip to neck
        out=[]
        for base in(PX,PD,YS): out.append(f" lda.b {h(base+2)}\n sec\n sbc.b {h(base)}\n{asr(sh)}\n eor.w #$ffff\n sec\n adc.b {h(base+2)}")
        return out
    order=sorted(JOBS); zo=lambda z:0 if not z else 4*abs(z)-2+(2 if z<0 else 0)
    for j in order:
        p,z=JOBS[j]
        if p>=20: X_,D_,Y_=part(p,2 if p==20 else 4)
        else: X_,D_,Y_=(f" lda.b {h(b+2*p)}" for b in(PX,PD,YS))
        if p>=20: e(Y_+f"\n sta.b {h(t0)}"); yv=h(t0)
        else: yv=h(YS+2*p)
        e(X_+(f"\n clc\n adc.b {h(ZS+zo(z))}" if z else "")); 
        if j in SHJ: e(f" sta.b {h(t2)}")
        e(f" clc\n adc.w #{64*256}\n sta.l ${0x0c80+2*j:06x}"); e(D_+(f"\n clc\n adc.b {h(ZC+zo(z))}" if z else "")+f"\n sta.b {h(t1)}\n{asr(2)}\n sta.b {h(t3)}\n sec\n sbc.b {yv}\n clc\n adc.w #{93*256}\n sta.l ${0x0cc0+2*j:06x}\n lda.b {yv}\n lsr\n lsr\n clc\n adc.b {h(t1)}\n sta.l ${0x0d00+2*j:06x}")
        if j in SHJ:
            i=SHJ.index(j); e(f" lda.b {yv}\n lsr\n sta.b {h(t1)}\n lsr\n lsr\n clc\n adc.b {h(t1)}\n clc\n adc.b {h(t2)}\n jsr ManPx\n sta.l ${0x0d40+2*i:06x}\n lda.b {yv}\n lsr\n lsr\n eor.w #$ffff\n sec\n adc.b {h(t3)}\n jsr ManPx\n sta.l ${0x0d80+2*i:06x}")
    U=lambda i,k:f"${0x0d40+0x40*k+2*i:06x}"      # and four more blobs half way: thighs and shins
    for n,(i,j) in enumerate(((SHJ.index(0),SHJ.index(11)),(SHJ.index(0),SHJ.index(15)),(SHJ.index(11),SHJ.index(13)),(SHJ.index(15),SHJ.index(17)))):
        for k in(0,1): e(f" lda.l {U(i,k)}\n clc\n adc.l {U(j,k)}\n{asr(1)}\n sta.l {U(11+n,k)}")
    e(" lda.w #$7fff"); [e(f" cmp.b {h(4*p+2)}\n bcc .g{p}\n lda.b {h(4*p+2)}\n.g{p}") for p in range(1,13)]; e(" sec\n sbc.w #$0480\n bpl .g\n lda.w #0\n.g sta.l $00008c")      # how far he is off the ground
    e(" rts")
    a,b=h(0xf0),h(0xf2); e(f"ManPx:\n{asr(1)}\n sta.b {a}\n{asr(1)}\n sta.b {b}\n clc\n adc.b {a}\n sta.b {a}\n lda.b {b}\n{asr(2)}\n sta.b {b}\n clc\n adc.b {a}\n sta.b {a}\n lda.b {b}\n{asr(1)}\n clc\n adc.b {a}\n asl\n xba\n and.w #$00ff\n bcc +\n ora.w #$ff00\n+ rts")      # * 1.6875, whole pixels
    return "\n".join(o)+"\n"
