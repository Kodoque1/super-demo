; ================================================================= 1. chrome balls. the floor is mode 7; the balls are sprites whose two moving bit planes are worked out every frame:
; for each ball, U bitmap (sideways phase, height) XOR V bitmap (forward phase, height). a bitmap holds, for every pixel, on which side of a floor line its mirrored ray lands.
!cx = $60            ; camera, 1/16 texel (32 texels = one floor square)
!cz = $62
!vx = $64
!k = $66
!cell = $68
!pu = $6a
!pv = $6c
!wb = $6e            ; window table being written
!h = $70             ; heights 0-63, four words
!acc = $78
!stp = $7a
!n = $7c
!ptr = $7e
!w = $80
!shot = $82
!vz = $84
!tb = $86            ; bounce clocks
!attr = $88

InBall:
 lda !t4
 bne .s1
 ldx #$0000
 stx !dst
 ldx #FloorMap
 lda.b #FloorMap>>16
 ldy #$4000
 jsr VramLo
 ldx #$0000
 stx !dst
 ldx #FloorChr
 lda.b #FloorChr>>16
 ldy #$0100
 jmp VramHi
.s1 cmp #$01
 bne .s2
 lda !scene
 beq .pg0
 cmp #$01
 beq .pg1
 %vram(Page2,8192,$6000)
 %vram(BallObj,8192,$7000)
 %palette(BallPal2)
 rts
.pg0
 %vram(Page0,8192,$6000)
 %vram(BallObj,8192,$7000)
 %palette(BallPal0)
 rts
.pg1
 %vram(Page1,8192,$6000)
 %vram(BallObj,8192,$7000)
 %palette(BallPal1)
 rts
.s2 cmp #$02
 beq +
 rts
+ lda #$07
 sta $2105
 lda #$43             ; 8x8 and 64x64 sprites
 sta $2101
 stz $211a
 stz $211c
 stz $211c
 stz $211d
 stz $211d
 lda #$02             ; add the sub screen (the floor), halve: glossy reflections and shadows
 sta $2130
 lda #$70
 sta $2131
 lda #$aa             ; both windows, inside, on the floor layer
 sta $2123
 stz $212a
 lda #$01
 sta $212e
 stz $212f
 stz $2125
 %hdma(1,2,$1b,M7A)
 %hdma(2,2,$1e,M7D)
 %hdma(3,1,$26,!WT)
 %hdma(4,1,$28,!WT)
 lda #$7e
 sta $4334
 sta $4344
 %hdma(5,1,$2c,BallTM)
 %hdma(6,3,$21,BallC20)
 %hdma(7,3,$21,BallC10)
 rep #$20
 lda !scene
 and #$00ff
 asl
 tax
 lda .c2,x
 sta $4362
 lda .c1,x
 sta $4372
 %a8()
 lda #$fe
 sta !hdm
 rep #$20
 stz !cx
 stz !cz
 stz !tb
 stz !wb
 lda !scene
 and #$00ff
 sta !shot
 ldx #$0000

.cp lda !shot
 cmp #$0001
 beq +
 lda Skel0,x
 bra ++
+ lda Skel1,x
++ sta !WT,x
 sta !WT+$100,x
 inx
 inx
 cpx #$0100
 bne .cp
 ldx #$0ffe
 lda !shot
 beq .p0
 cmp #$0001
 beq .p1
- lda.l Pb2,x
 sta !PB,x
 dex
 dex
 bpl -
 bra .pd
.p0
- lda.l Pb0,x
 sta !PB,x
 dex
 dex
 bpl -
 bra .pd
.p1
- lda.l Pb1,x
 sta !PB,x
 dex
 dex
 bpl -
.pd ;m16
 %a8()
 rts

.c1 dw BallC10,BallC11,BallC12
.c2 dw BallC20,BallC21,BallC22
macro gap(n)
!g #= <n>
if !g > 127
 db 127,1,0
!g #= !g-127
endif
 db !g,1,0
endmacro
macro room(n)
 db $80|<n>
 fill (<n>)*2
endmacro
fillbyte $00
Skel0:
 %gap(!SY0)
.s0a: %room(!SN0)
 db 1,1,0,0
 padbyte $00
 pad Skel0+$80
 db 127,1,0,97,1,0,0
 pad Skel0+$100
Skel1:
 %gap(!SY3)
.s3a: %room(!SN3)
 %gap(!SY1-!SY3-!SN3)
.s1a: %room(!SN1)
 db 1,1,0,0
 pad Skel1+$80

 %gap(!SY2)
.s2a: %room(!SN2)
 db 1,1,0,0
 pad Skel1+$100

; the last shot: three hits of light with the last three beats, then a slow fade under the ringing chord
Finale:
 lda !scene
 cmp #$08
 bne .x
 lda !trans
 bne .x
 rep #$20
 lda !st
 sec
 sbc #288
 bmi .x16
 cmp #60
 bcs .fade
- cmp #24
 bcc +
 sbc #24
 bra -
+ asl
 clc
 adc #$0005
 cmp #$0010
 bcc +
 lda #$000f
+ %a8()
 sta !bri
 rts
.fade ;m16
 lda #384
 sec
 sbc !st
 bpl +
 lda #$0000
+ lsr
 cmp #$0010
 bcc +
 lda #$000f
+ %a8()
 sta !bri
 rts
.x16 ;m16
 %a8()
.x ;m8
 rts

UpBall:
 jsr Finale
 ; ---- fly
 rep #$20
 lda !st
 lsr
 and #$00ff
 tax
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !t0
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !cx
 sta !cx
 lda !tb
- cmp #24
 bcc +
 sbc #24
 bra -
+ asl
 tax
 lda surge,x          ; a push on every beat
 clc
 adc !cz
 sta !cz
 lda !cx
 lsr
 lsr
 lsr
 lsr
 and #$03ff
 sta !M7+4
 sec
 sbc #128
 and #$1fff
 sta !M7
 lda !cz
 lsr
 lsr
 lsr
 lsr
 and #$03ff
 sta !M7+6
 clc
 adc #!M7N
 and #$1fff
 sta !M7+2
 lda !wb
 eor #$0100
 sta !wb
 inc !tb
 lda !shot
 cmp #$0001
 bne .hero
 jmp .three

; ---- one giant ball, four sprites wide open
.hero
 stz !h
 ldy #$0000
 jsr Phase0
 ldy #$0000
- sty !cell
 tya
 ldx !shot
 beq +
 clc
 adc #!BU4-!BU0
+ clc
 adc #!BU0
 jsr Reflect
 ldy !cell
 iny
 cpy #$0004
 bne -
 lda !tb
 cmp #$0003
 bcs +
 lda #Skel0_s0a-Skel0+1
 clc
 adc !wb
 adc #!WT
 sta !ptr
 ldx #$0000
 jsr Shadow
+ lda !wb
 clc
 adc #!WT
 sta !HP+4
 adc #$0080
 sta !HP+6
 %a8()
 lda #$02
 sta !pages
 ldx #!BX0+!GX0
 lda by0
 clc
 adc #!GY0
 jsr Glint
 lda #$02
 sta !ssz
 ldx #!BX0
 lda by0
 ldy #$3200           ; palette 1
 jsr Big4
 rep #$20
 lda gy0
 tax
 %a8()
 txa
 ldx #!BX0
 ldy #$b802
 jmp Big4F

; ---- three balls on the beat
.three
 ldx #$0004
- lda !tb
 clc
 adc .off,x
.md cmp #48
 bcc +
 sbc #48
 bra .md
+ tay
 lda bounce,y
 and #$00ff
 sta !h,x
 dex
 dex
 bpl -
 ldy #$0002
 jsr Phase0
 lda !h
 tay
 lda bh1,y
 and #$00ff
 clc
 adc #!BU1
 ldy #$0000
 sty !cell
 jsr Reflect
 ldy #$0004
 jsr Phase0
 lda !h+2
 tay
 lda bh2,y
 and #$00ff
 clc
 adc #!BU2
 ldy #$0001
 sty !cell
 jsr Reflect
 ldy #$0006
 jsr Phase0
 lda !h+4
 tay
 lda bh3,y
 and #$00ff
 clc
 adc #!BU3
 ldy #$0002
 sty !cell
 jsr Reflect
 ; shadows
 lda #Skel1_s1a-Skel1+1
 clc
 adc !wb
 adc #!WT
 sta !ptr
 ldx #$0002
 jsr Shadow
 lda #Skel1_s2a-Skel1+1
 clc
 adc !wb
 adc #!WT
 sta !ptr
 ldx #$0004
 jsr Shadow
 lda #Skel1_s3a-Skel1+1
 clc
 adc !wb
 adc #!WT
 sta !ptr
 ldx #$0006
 jsr Shadow
 lda !wb
 clc
 adc #!WT
 sta !HP+4
 adc #$0080
 sta !HP+6
 %a8()
 lda #$02
 sta !pages
 sta !ssz
 jsr Chimes
 ldx #!BX1+!GX1
 ldy !h
 lda by1,y
 clc
 adc #!GY1
 jsr Glint
 ; front, right, back; each with the two others in it; then their images in the floor
 ldx #$0000
 jsr Minis
 ldy !h
 lda by1,y
 sta !sy
 ldx #!BX1
 lda #$00
 ldy #$0032
 jsr .big
 ldx #$0002
 jsr Minis
 ldy !h+2
 lda by2,y
 sta !sy
 ldx #!BX2
 lda #$08
 ldy #$0034
 jsr .big
 ldx #$0004
 jsr Minis
 ldy !h+4
 lda by3,y
 sta !sy
 ldx #!BX3
 lda #$80
 ldy #$0036
 jsr .big
 rep #$20
 lda !h
 asl
 tay
 lda gy1,y
 cmp #224
 %a8()
 bcs +
 sta !sy
 ldx #!BX1
 lda #$00
 ldy #$00b8
 jsr .big
+ rep #$20
 lda !h+2
 asl
 tay
 lda gy2,y
 cmp #224
 %a8()
 bcs +
 sta !sy
 ldx #!BX2
 lda #$08
 ldy #$00ba
 jsr .big
+ rep #$20
 lda !h+4
 asl
 tay
 lda gy3,y
 cmp #224
 %a8()
 bcs +
 sta !sy
 ldx #!BX3
 lda #$80
 ldy #$00bc
 jsr .big
+ rts
.big ;m8
 sta !stl
 stx !sx
 sty !t0
 lda !t0
 sta !sat
 jmp Spr
.off dw 0,16,32

; every landing rings
Chimes: ;m8
 ldx #$0000
.l lda !h,x
 bne .n
 lda !adv
 beq .n
 phx
 rep #$20
 lda .n_,x
 tax
 %a8()
 lda #$01
 jsr Spc
 plx
.n inx
 inx
 cpx #$0006
 bne .l
 rts
.n_ dw $5105|(15<<3),$4c06|(15<<3),$5507|(15<<3)

; a star on the highlight, for a moment after every beat. X = x, A = y
Glint: ;m8
 sta !sy
 stx !sx
 rep #$20
 lda !tb
- cmp #24
 bcc +
 sbc #24
 bra -
+ cmp #10
 %a8()
 bcc +
 rts
+ tax
 lda .f,x
 sta !stl
 lda #$31
 sta !sat
 stz !ssz
 jsr Spr
 inc !stl
 lda !sx
 clc
 adc #$08
 sta !sx
 jsr Spr
 lda !stl
 clc
 adc #$10
 sta !stl
 lda !sy
 clc
 adc #$08
 sta !sy
 jsr Spr
 dec !stl
 lda !sx
 sec
 sbc #$08
 sta !sx
 jmp Spr
.f db $a0,$a2,$a4,$a4,$a4,$a4,$a2,$a2,$a0,$a0

; the two other balls, as seen in ball X/2: position from both heights
Minis: ;m8
 rep #$20
 lda !h,x             ; own height, 8 steps
 lsr
 lsr
 lsr
 asl
 asl
 asl
 asl
 asl
 asl
 sta !t3              ; * 16 heights * 4 bytes
 lda .mx,x
 sta !t0              ; x of the big sprite
 phx
 lda !h,x
 tay
 lda .my,x
 sta !t1
 lda (!t1),y
 and #$00ff
 sta !t1              ; and its y
 plx
 phx
 txa
 asl
 tax
 lda .o,x
 tay
 lda .p,x
 jsr .one
 plx
 txa
 asl
 tax
 lda .o+2,x
 tay
 lda .p+2,x
 jsr .one
 %a8()
 lda #$02             ; Reflect's big sprites are size 1
 sta !ssz
 rts
.one ;m16               ; A = table of this pair, Y = the other ball * 2
 clc
 adc !t3
 sta !t2
 tya
 lsr
 inc
 asl
 ora #$0031           ; its own colours
 %a8()
 sta !sat
 rep #$20
 tyx
 lda !h,x
 and #$003c
 clc
 adc !t2
 tax
 lda $0002,x
 and #$00ff
 bne +
 rts                  ; hidden
+ sta !t4
 %a8()
 stz !ssz
 lda !t4
 sta !stl
 lda $0001,x
 clc
 adc !t1
 sta !sy
 lda $0000,x
 clc
 adc !t0
 sta !sx
 stz !sx+1
 jsr Spr
 inc !stl
 lda !sx
 clc
 adc #$08
 sta !sx
 jsr Spr
 lda !stl
 clc
 adc #$10
 sta !stl
 lda !sy
 clc
 adc #$08
 sta !sy
 jsr Spr
 dec !stl
 lda !sx
 sec
 sbc #$08
 sta !sx
 jsr Spr
 rep #$20
 rts
.mx dw !BX1,!BX2,!BX3
.my dw by1,by2,by3
.o dw 2,4, 0,4, 0,2
.p dw mini+0,mini+512, mini+1024,mini+1536, mini+2048,mini+2560

; four 64 x 64 sprites. X = x, A = y, Y = palette bits
Big4: ;m8
 sta !sy
 stx !t2
 lda #$32
 sta !sat
 lda !sy
 sta !t3
 stx !sx
 lda #$00
 sta !stl
 jsr Spr
 rep #$20
 lda !t2
 clc
 adc #64
 sta !sx
 %a8()
 lda #$08
 sta !stl
 jsr Spr
 ldx !t2
 stx !sx
 lda !t3
 clc
 adc #64
 sta !sy
 lda #$80
 sta !stl
 jsr Spr
 rep #$20
 lda !t2
 clc
 adc #64
 sta !sx
 %a8()
 lda #$88
 sta !stl
 jmp Spr
; the same upside down (only its top half can be on screen)
Big4F: ;m8
 sta !sy
 cmp #224
 bcc +
 rts
+ stx !t2
 stx !sx
 lda #$b8
 sta !sat
 lda #$80
 sta !stl
 jsr Spr
 rep #$20
 lda !t2
 clc
 adc #64
 sta !sx
 %a8()
 lda #$88
 sta !stl
 jmp Spr

; floor phase under ball Y/2 -> pu (0-31), pv (0-15): one full square of V is the same as one of U
Phase0: ;m16
 lda !cx
 lsr
 lsr
 lsr
 lsr
 lsr
 clc
 adc .u,y
 sta !pu
 lda !cz
 lsr
 lsr
 lsr
 lsr
 lsr
 clc
 adc .v,y
 and #$001f
 cmp #$0010
 bcc +
 sbc #$0010
 pha
 lda !pu
 clc
 adc #$0010
 sta !pu
 pla
+ sta !pv
 lda !pu
 and #$001f
 sta !pu
 rts
.u dw !BPU0,!BPU1,!BPU2,!BPU3
.v dw !BPV0,!BPV1,!BPV2,!BPV3

; A = table number (U bank, V half bank), !cell = which 64 x 64 block of the page
Reflect: ;m16
 sta !t0
 lsr
 sta !t1              ; V: bank $c0 + n/2
 lda #$0000
 bcc +
 lda #$4000
+ sta !t2
 lda !pv
 xba
 asl
 asl                  ; 1 KB each
 clc
 adc !t2
 adc #$8000
 sta $4302
 %a8()
 lda !t1
 clc
 adc #$c0
 sta $4304
 ldx #!SCR
 stx $2181
 stz $2183
 ldx #$8000
 stx $4300
 ldx #$0400
 stx $4305
 lda #$01
 sta $420b            ; V bitmap into the scratch page
 lda !pu
 asl
 asl
 clc
 adc #$80
 xba
 lda #$00
 tay                  ; U bitmap = bank:Y
 lda !shot
 asl
 asl
 ora !cell
 asl
 rep #$20
 and #$00ff
 tax
 lda !t0
 clc
 adc #$0090
 %a8()
 phb
 pha
 plb
 rep #$20
 jsr (.c,x)
 %a8()
 plb
 rep #$20
 rts
.c dw .x00,.x01,.x02,.x03,.x10,.x11,.x12,.x13,.x20,.x21,.x22,.x23
.x00 jsl Xor0_0|$800000
 rts
.x01 jsl Xor0_1|$800000
 rts
.x02 jsl Xor0_2|$800000
 rts
.x03 jsl Xor0_3|$800000
 rts
.x10 jsl Xor1_0|$800000
 rts
.x11 jsl Xor1_1|$800000
 rts
.x12 jsl Xor1_2|$800000
 rts
.x20 jsl Xor2_0|$800000
 rts
.x21 jsl Xor2_1|$800000
 rts
.x22 jsl Xor2_2|$800000
 rts
.x23 jsl Xor2_3|$800000
 rts
.x13 rts

; X = ball * 2: one pair of window edges per line of its shadow. the higher the ball, the further the shadow
Shadow: ;m16
 lda .hp,x
 sta !t0
 lda .dx,x            ; sideways at rest, 8.8 pixels at the first line
 sta !acc
 lda .ds,x
 sta !stp
 txa
 beq .go
 dex
 dex
 lda !h,x             ; + height * slope
 inx
 inx
 %a8()
 sta $4202
 lda .hs,x
 sta $4203
 rep #$20
 nop
 nop
 lda !acc
 clc
 adc $4216
 adc $4216
 adc $4216
 adc $4216
 sta !acc
 dex
 dex
 lda !h,x
 inx
 inx
 %a8()
 sta $4202
 lda .ht,x
 sta $4203
 rep #$20
 nop
 nop
 lda !stp
 clc
 adc $4216
 sta !stp
.go
 lda .sn,x
 sta !n
 lda .sx,x
 sta !t1
 lda .sw,x
 sta !t2
 ldx !ptr
 ldy #$0000
.l lda !acc
 clc
 adc !stp
 sta !acc
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !t3
 lda (!t1),y
 and #$00ff
 clc
 adc !t3
 sta !t3              ; middle
 lda (!t2),y
 and #$00ff
 sta !w
 lda !t3
 sec
 sbc !w
 bpl +
 lda #$0000
+ cmp #$0100
 bcs .none
 %a8()
 sta $0000,x
 rep #$20
 lda !t3
 clc
 adc !w
 bmi .none
 cmp #$0100
 bcc +
 lda #$00ff
+ %a8()
 sta $0001,x
.nx ;m8
 rep #$20
 inx
 inx
 iny
 cpy !n
 bne .l
 rts
.none ;m16
 lda #$0001
 sta $0000,x
 %a8()
 bra .nx
.hp dw 0,0,0,0
.dx dw !SDX0,!SDX1,!SDX2,!SDX3
.ds dw !SDS0,!SDS1,!SDS2,!SDS3
.hs dw 0,!SHX1,!SHX2,!SHX3
.ht dw 0,!SHS1,!SHS2,!SHS3
.sn dw !SN0,!SN1,!SN2,!SN3
.sx dw sx0,sx1,sx2,sx3
.sw dw sw0,sw1,sw2,sw3
