; ================================================================= 9. a wrecking ball and 24 blocks. rigid bodies: every block has a place, a turn and their speeds; contacts push along the shortest way out and rub.
!qx = $0800
!qy = $0830
!qa = $0860
!qvx = $0890
!qvy = $08c0
!qw = $08f0
!qpx = $0920          ; two round contact shapes per block: a, then b at +$60
!qpy = $0950
!qax = $09e0         ; corners from the middle
!qay = $0a10
!qbx = $0a40
!qby = $0a70
!qxl = $0b00
!qxr = $0c00
!qph = $70           ; pendulum angle, 8.8
!qpv = $72
!qhx = $74           ; iron ball, 1/256 pixel
!qhy = $76
!qhv = $78
!qon = $7a           ; the wall has been touched
!qi = $7c
!qj = $7e
!qfx = $80
!qfy = $82
!qrx = $84
!qry = $86
!qdx = $88
!qdy = $8a
!qm0 = $8c
!qm1 = $8e
!qms = $90
!qn = $92
!qt = $94
!qci = $96
!qcj = $98
!qs = $9a
!qy0 = $9c
!qy1 = $9e
!qe0 = $a0
!qe1 = $a2
!qf0 = $a4
!qf1 = $a6
!qcol = $a8
!qox = $aa
!qoy = $ac
!qjv = $ae
!qsub = $b0
!WPX = 46

UpWall:
 rep #$20
 lda !cpc             ; held back until the first picture is up
 cmp #$0002
 bcs +
 lda #$c800           ; let go from the left
 sta !qph
 stz !qpv
+ ; ---- a pendulum: speed -= sin(angle) * g / length
 lda !qph+1
 and #$00ff
 sec
 sbc #$0040
 and #$00ff
 tax
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !t5
 %asr16()
 %asr16()
 %asr16()
 sta !t0
 lda !qpv
 sec
 sbc !t0
 sta !qpv
 clc
 adc !qph
 sta !qph
 lda !t5              ; x = 84 + 92 sin, y = -22 + 92 cos
 sta !mx
 lda #92
 sta !my
 jsr Smul
 asl
 sta !t5
 clc
 adc #!WPX
 xba
 and #$ff00
 sta !qhx
 lda !qph+1
 and #$00ff
 tax
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !mx
 lda #92
 sta !my
 jsr Smul
 asl
 sta !t6
 sec
 sbc #26
 bpl +
 lda #$0000
+ xba
 and #$ff00
 sta !qhy
 lda !qpv             ; speed of the ball along x, pixels a step
 asl
 asl
 asl
 sec
 sbc !qpv
 sta !qhv
 lda !qon             ; the ground shakes
 beq .calm
 cmp #$0010
 bcs .calm
 inc !qon
 cmp #$0001
 bne +
 %a8()
 ldx #$3004|(4<<3)    ; crash
 lda #$01
 jsr Spc
 rep #$20
 lda #$0001
+ eor #$000f
 lsr
 sta !t0
 lda !fr
 lsr
 bcc +
 lda !t0
 eor #$ffff
 inc
 sta !t0
+ lda #112
 clc
 adc !t0
 sta !csy
.calm
 ; ---- ball and cable
 lda !t5
 asl
 clc
 adc #!WPX*2-16
 sta !sx
 lda !t6
 sec
 sbc #26+44
 asl
 clc
 adc !csy
 sec
 sbc #16
 sta !t4
 cmp #$ffe0
 bcs +
 cmp #200
 bcs .noball
+ %a8()
 lda #$02
 sta !ssz
 lda #$32
 sta !sat
 stz !stl
 lda !t4
 sta !sy
 jsr Spr
.noball rep #$20
 lda !t5              ; links: 9 steps back along the cable
 %asr16()
 %asr16()
 sta !t0
 lda !t6
 lsr
 lsr
 sta !t1
 lda !t5
 asl
 clc
 adc #!WPX*2-4
 sta !t2
 lda !t4
 clc
 adc #12
 sta !t3
 lda #$0007
 sta !t6
.lk lda !t2
 sec
 sbc !t0
 sta !t2
 sta !sx
 lda !t3
 sec
 sbc !t1
 sta !t3
 cmp #24
 bcc .nl
 cmp #200
 bcs .nl
 %a8()
 sta !sy
 lda #$04
 sta !stl
 stz !ssz
 lda #$32
 sta !sat
 jsr Spr
 rep #$20
.nl dec !t6
 bne .lk
 %a8()
 rts

TkWall:
 rep #$30
 ldx #!WAN*2-2
- lda WaX0,x
 sta !qx,x
 lda WaY0,x
 sta !qy,x
 stz !qa,x
 stz !qvx,x
 stz !qvy,x
 stz !qw,x
 dex
 dex
 bpl -
.f lda #$0003
 jsr CvPace
 lda #$0001
 sta !qsub
.sub jsr WaShape
 jsr WaBall
 lda !qon
 beq +
 jsr WaPairs
 jsr WaFloor
 jsr WaMove
+ dec !qsub
 bne .sub
 jsr WaShape
 jsr CvWipe
 ; ---- block by block, from the bottom left: side, top, front
 stz !qi
.d1 jsr WaTrace
 lda #$0003
 sta !qox
 lda #$fffe
 sta !qoy
 ldx !qi
 lda WaCo+(!WAN*2),x
 jsr WaFill
 lda #$0001
 sta !qox
 lda #$fffe
 sta !qoy
 ldx !qi
 lda WaCo+(!WAN*4),x
 jsr WaFill
 stz !qox
 stz !qoy
 ldx !qi
 lda WaCo,x
 jsr WaFill
 inc !qi
 inc !qi
 lda !qi
 cmp #!WAN*2
 bcc .d1
 jsr CvShow
 jmp .f

WaShape: ;m16         ; corners and contact shapes from the turn
 ldx #!WAN*2-2
- lda !qa+1,x
 and #$00ff
 asl
 tay
 lda WaAx,y
 sta !qax,x
 lda WaAy,y
 sta !qay,x
 lda WaBx,y
 sta !qbx,x
 lda WaBy,y
 sta !qby,x
 lda WaEx,y
 clc
 adc !qx,x
 sta !qpx,x
 lda !qx,x
 sec
 sbc WaEx,y
 sta !qpx+$60,x
 lda WaEy,y
 clc
 adc !qy,x
 sta !qpy,x
 lda !qy,x
 sec
 sbc WaEy,y
 sta !qpy+$60,x
 dex
 dex
 bpl -
 rts

; push from table: A = |dx|, |dy| in half pixels -> X = index, 20 a row
WaBall: ;m16
 lda #!WAN*2-2
 sta !qi
.i ldx !qi
 jsr .one
 lda !qi
 clc
 adc #$0060
 tax
 jsr .one
 dec !qi
 dec !qi
 bpl .i
 rts
.one stx !qci
 lda !qpx,x
 sec
 sbc !qhx
 sta !qdx
 bpl +
 eor #$ffff
 inc
+ cmp #$0d00
 bcs .x
 asl
 xba
 and #$00ff
 sta !qrx
 lda !qpy,x
 sec
 sbc !qhy
 sta !qdy
 bpl +
 eor #$ffff
 inc
+ cmp #$0d00
 bcs .x
 asl
 xba
 and #$00ff
 sta !qry
 jsr .ix26
 lda WaG,x
 beq .y
 sta !qfx
 lda !qrx
 ldx !qry
 sta !qry
 stx !qrx
 jsr .ix26
 lda WaG,x
 sta !qfy
.go lda !qon
 bne +
 inc !qon
+ jsr WaSigns
 ldx !qi
 lda !qhv             ; and drag them along
 sec
 sbc !qvx,x
 %asr16()
 clc
 adc !qfx
 sta !qfx
 jmp WaPush
.y lda !qrx            ; straight above or below: no sideways part
 bne .x
.x rts
.ix26 lda !qrx
 asl
 sta !qt
 asl
 asl
 clc
 adc !qt
 sta !qt              ; 10
 lda !qrx
 asl
 asl
 asl
 asl
 clc
 adc !qt              ; 26
 clc
 adc !qry
 asl
 tax
 rts

WaSigns: ;m16
 lda !qdx
 bpl +
 lda !qfx
 eor #$ffff
 inc
 sta !qfx
+ lda !qdy
 bpl +
 lda !qfy
 eor #$ffff
 inc
 sta !qfy
+ rts

; force (qfx, qfy) on block qi through contact shape qci: speed, and turn = arm x force
WaPush: ;m16
 ldx !qi
 lda !qvx,x
 clc
 adc !qfx
 sta !qvx,x
 lda !qvy,x
 clc
 adc !qfy
 sta !qvy,x
 ldy !qci
 lda !qpx,y
 sec
 sbc !qx,x
 sta !qrx
 lda !qpy,y
 sec
 sbc !qy,x
 sta !qry
WaTurn: ;m16          ; arm in qrx, qry (1/256 pixel)
 lda !qrx
 jsr .r
 sta !qm1
 lda !qfy
 sta !qm0
 jsr TMul
 sta !qt
 lda !qry
 jsr .r
 sta !qm1
 lda !qfx
 sta !qm0
 jsr TMul
 eor #$ffff
 sec
 adc !qt              ; force * arm / 16
 asl
 asl
 asl
 asl
 sta !qt
 asl
 clc
 adc !qt
 cmp #$8000
 ror
 ldx !qi
 clc
 adc !qw,x
 sta !qw,x
 rts
.r %asr16()
 %asr16()
 %asr16()
 %asr16()
 rts

WaPairs: ;m16
 lda #!WAN*2-2
 sta !qi
.i lda !qi
 dec
 dec
 sta !qj
.j ldx !qi
 ldy !qj
 lda !qx,x
 sec
 sbc !qx,y
 clc
 adc #$0f80
 cmp #$1f00
 bcs .nj
 lda !qy,x
 sec
 sbc !qy,y
 clc
 adc #$0f80
 cmp #$1f00
 bcs .nj
 stx !qci
 sty !qcj
 jsr .con
 lda !qi
 clc
 adc #$0060
 sta !qci
 jsr .con
 lda !qj
 clc
 adc #$0060
 sta !qcj
 jsr .con
 lda !qi
 sta !qci
 jsr .con
.nj dec !qj
 dec !qj
 bpl .j
 dec !qi
 dec !qi
 bne .i
 rts
.con ldx !qci
 ldy !qcj
 lda !qpx,x
 sec
 sbc !qpx,y
 sta !qdx
 bpl +
 eor #$ffff
 inc
+ cmp #$0980
 bcs .x
 asl
 xba
 and #$00ff
 sta !qrx
 lda !qpy,x
 sec
 sbc !qpy,y
 sta !qdy
 bpl +
 eor #$ffff
 inc
+ cmp #$0980
 bcs .x
 asl
 xba
 and #$00ff
 sta !qry
 jsr .ix
 lda WaF,x
 beq .x
 sta !qfx
 lda !qrx
 ldx !qry
 sta !qry
 stx !qrx
 jsr .ix
 lda WaF,x
 sta !qfy
 jsr WaSigns
 ldx !qi
 ldy !qj
 lda !qvx,y           ; rub: they share a little of their speeds
 sec
 sbc !qvx,x
 %asr16()
 %asr16()
 %asr16()
 clc
 adc !qfx
 sta !qfx
 lda !qvy,y
 sec
 sbc !qvy,x
 %asr16()
 %asr16()
 %asr16()
 clc
 adc !qfy
 sta !qfy
 jsr WaPush
 lda !qfx
 eor #$ffff
 inc
 sta !qfx
 lda !qfy
 eor #$ffff
 inc
 sta !qfy
 lda !qi
 pha
 lda !qci
 pha
 lda !qj
 sta !qi
 lda !qcj
 sta !qci
 jsr WaPush
 pla
 sta !qci
 pla
 sta !qi
.x rts
.ix lda !qrx           ; * 20
 asl
 asl
 clc
 adc !qrx
 asl
 asl
 clc
 adc !qry
 asl
 tax
 rts

; the floor meets the true corners
WaFloor: ;m16
 lda #!WAN*2-2
 sta !qi
.i ldx !qi
 lda !qy,x
 cmp #!WAFL-$0a00
 bcc .n
 lda !qax,x
 sta !qrx
 lda !qay,x
 sta !qry
 jsr .c
 ldx !qi
 lda !qax,x
 eor #$ffff
 inc
 sta !qrx
 lda !qay,x
 eor #$ffff
 inc
 sta !qry
 jsr .c
 ldx !qi
 lda !qbx,x
 sta !qrx
 lda !qby,x
 sta !qry
 jsr .c
 ldx !qi
 lda !qbx,x
 eor #$ffff
 inc
 sta !qrx
 lda !qby,x
 eor #$ffff
 inc
 sta !qry
 jsr .c
.n dec !qi
 dec !qi
 bpl .i
 rts
.c ldx !qi
 lda !qy,x
 clc
 adc !qry
 sec
 sbc #!WAFL-$0100
 bmi .x
 cmp #$0400
 bcc +
 lda #$0400
+ lsr
 lsr
 sta !qt              ; push up
 lda !qw,x            ; speed of the corner: vy + turn * arm
 sta !qm0
 lda !qrx
 jsr WaTurn_r
 sta !qm1
 jsr TMul
 sta !qdy
 %asr16()
 clc
 adc !qdy
 %asr16()
 %asr16()             ; about right: 2 pi / 256 * 16
 clc
 adc !qvy,x
 %asr16()
 %asr16()
 clc
 adc !qt
 eor #$ffff
 inc
 bpl .x
 sta !qfy
 lda !qvx,x
 %asr16()
 %asr16()
 eor #$ffff
 inc
 sta !qfx
 lda !qvx,x
 clc
 adc !qfx
 sta !qvx,x
 lda !qvy,x
 clc
 adc !qfy
 sta !qvy,x
 jmp WaTurn
.x rts

WaMove: ;m16
 ldx #!WAN*2-2
- lda !qvy,x
 clc
 adc #$0130
 sta !qvy,x
 clc
 adc !qy,x
 sta !qy,x
 lda !qvx,x
 clc
 adc !qx,x
 cmp #150*256
 bcc +
 lda #0
 sta !qvx,x
 lda #150*256
+ sta !qx,x
 lda !qw,x            ; air and friction
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 eor #$ffff
 sec
 adc !qw,x
 cmp #$0b00
 bmi +
 lda #$0b00
+ cmp #$f500
 bpl +
 lda #$f500
+ sta !qw,x
 clc
 adc !qa,x
 sta !qa,x
 dex
 dex
 bpl -
 rts

; A = m0 * m1 >> 8 for the background (the interrupt shares the multiplier)
TMul: ;m16
 lda !qm0
 eor !qm1
 sta !qms
 lda !qm0
 bpl +
 eor #$ffff
 inc
 sta !qm0
+ lda !qm1
 bpl +
 eor #$ffff
 inc
 sta !qm1
+ sep #$20
 sei
 lda !qm1
 sta $4202
 lda !qm0
 sta $4203
 nop
 nop
 lda !qm0+1
 ldy $4216
 sta $4203
 rep #$20
 tya
 xba
 and #$00ff
 clc
 adc $4216
 cli
 bit !qms
 bpl +
 eor #$ffff
 inc
+ rts

; outline of block qi -> left and right end of every row, qy0..qy1
WaTrace: ;m16
 ldx !qi
 lda !qx,x
 sta !qdx
 lda !qy,x
 sta !qdy
 lda #$7fff
 sta !qy0
 stz !qy1
 ; corners in turn: a (right top), b (right bottom), -a, -b
 lda !qdx
 clc
 adc !qax,x
 sta !qe0
 sta !qrx
 lda !qdy
 clc
 adc !qay,x
 sta !qf0
 sta !qry
 lda !qdx
 clc
 adc !qbx,x
 sta !qe1
 lda !qdy
 clc
 adc !qby,x
 sta !qf1
 jsr .edge
 ldx !qi
 lda !qdx
 sec
 sbc !qax,x
 sta !qe1
 lda !qdy
 sec
 sbc !qay,x
 sta !qf1
 jsr .edge
 ldx !qi
 lda !qdx
 sec
 sbc !qbx,x
 sta !qe1
 lda !qdy
 sec
 sbc !qby,x
 sta !qf1
 jsr .edge
 lda !qrx
 sta !qe1
 lda !qry
 sta !qf1
.edge                 ; e0,f0 -> e1,f1. down: right side, up: left side
 lda !qf0+1
 and #$00ff
 sta !qt
 cmp !qy0
 bcs +
 sta !qy0
+ cmp !qy1
 bcc +
 sta !qy1
+ lda !qf1+1
 and #$00ff
 sec
 sbc !qt
 beq .done
 bcc .up
 ldx #$0000
 ldy !qt
 bra .go
.up eor #$ffff
 inc
 ldx #$0002
 pha
 lda !qf1+1
 and #$00ff
 tay
 pla
.go sta !qn
 stx !qs
 tya
 asl
 tay
 lda !qe1
 sec
 sbc !qe0
 cpx #$0000
 beq +
 eor #$ffff
 inc
+ jsr TDiv
 sta !qm1
 lda !qe0
 ldx !qs
 beq .r
 lda !qe1
 ldx !qn
.l sta !qxl,y
 clc
 adc !qm1
 iny
 iny
 dex
 bne .l
 bra .done
.r ldx !qn
.r1 sta !qxr,y
 clc
 adc !qm1
 iny
 iny
 dex
 bne .r1
.done lda !qe1
 sta !qe0
 lda !qf1
 sta !qf0
 rts

TDiv: ;m16            ; A / qn, signed. keeps y
 sta !qms
 cmp #$0000
 bpl +
 eor #$ffff
 inc
+ sei
 sta $4204
 sep #$20
 lda !qn
 sta $4206
 rep #$20
 nop
 nop
 nop
 nop
 nop
 nop
 lda $4214
 cli
 bit !qms
 bpl +
 eor #$ffff
 inc
+ rts

WaFill: ;m16          ; colour A, moved by qox, qoy
 sta !qcol
 lda !qy0
 asl
 tay
.row tya
 lsr
 clc
 adc !qoy
 cmp #88
 bcs .nx
 xba
 lsr
 adc !cbuf
 sta !qt
 lda !qxl,y           ; cut at the edge of the picture
 xba
 and #$00ff
 clc
 adc !qox
 cmp #128
 bcs .nx
 sta !qs
 adc !qt
 tax
 lda !qxr,y
 xba
 and #$00ff
 clc
 adc !qox
 cmp #128
 bcc +
 lda #128
+ sec
 sbc !qs
 beq .nx
 bmi .nx
 cmp #28
 bcs .nx
 asl
 phy
 tay
 lda .sp,y
 sta !qjv
 lda !qcol
 jsr .do
 ply
.nx iny
 iny
 tya
 lsr
 cmp !qy1
 bcc .row
 rts
.do jmp (!qjv)
.sp
!w = 0
while !w < 28
 dw .s!w
!w #= !w+1
endwhile
.s0 rts
.s1
 sep #$20
 sta.l $7f0000,x
 rep #$20
 rts
!w = 2
while !w < 28
.s!w
!k = 0
while !k < !w-1
 sta.l $7f0000+!k,x
!k #= !k+2
endwhile
if !w&1 == 1
 sta.l $7f0000+!w-2,x
endif
 rts
!w #= !w+1
endwhile
