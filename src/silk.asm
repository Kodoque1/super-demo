; ================================================================= 5. silk on a moving ball. a small neural network says how the cloth moves next (16 numbers), a matrix unfolds them into 13x13 points,
; and the points are drawn far to near with interpolated light. all of it runs in the background (silk2.asm); the ball itself, and everything on it, moves 60 times a second.
!kx = $60            ; ball, 1/4096 of its radius
!ky = $62
!kvx = $64
!kvy = $66
!ktx = $68
!kty = $6a
!krdy = $6c
!kup = $6d
!kfr = $6e           ; frames owed to the simulation
!cbf = $6f
!kc = $78
!so = $1700
!kz = $1740
!kp = $1760
!ku = $1780          ; ball speed at the last step

InSilk:
 lda !t4
 bne .s1
 ldx #$0000
 stx !dst
 ldx #SilkM
 lda.b #SilkM>>16
 ldy #$4000
 jsr VramLo
 %vram(StatObj,2048,$5400)
 rts
.s1 cmp #$01
 bne .s2
 ldx #$0000
 stx $2116
 ldx #$1908
 stx $4300
 ldx #.zero
 stx $4302
 lda.b #.zero>>16
 sta $4304
 ldx #$4000
 stx $4305
 lda #$01
 sta $420b
 rts
.s2 cmp #$02
 beq +
 rts
+ %palette(SilkPal)
 lda #$07
 sta $2105
 lda #$22
 sta $2101
 stz $211a
 lda #$11
 sta $212c
 stz $212d
 stz $212e
 stz $212f
 stz $2130
 stz $2131
 ldx #$0008
- lda .tab,x
 sta $1f08,x
 dex
 bpl -
 %hdma(7,0,$00,$1f08)
 stz $4374
 %hdma(6,3,$21,SilkG)
 lda #$c0
 sta !hdm
 lda #$ff
 sta !lbox
 lda #178
 sta !capy
 rep #$20
 ldx #$001e
- lda.l SilkZ,x
 sta !kp,x
 lda.l SilkZ+32,x
 sta !kz,x
 dex
 dex
 bpl -
 ldx #$000a
- stz !kx,x
 dex
 dex
 bpl -
 stz !krdy
 stz !kc
 stz !ku
 stz !ku+2
 lda #$0004
 sta !kfr
 lda #193
 sta !irql
 lda #SilkTask
 sta !bgp
 lda #SilkUp
 sta !uph
 %a8()
 rts
.zero db 0
.tab db 32,$80,127,0,33,0,1,$80,0

SilkUp:
 lda !krdy
 beq .no
 lda #$8c
 sta $2115
 ldx #$1900
 stx $4300
 stz $4302
 lda !kup
 sta $4303
 lda #$7f
 sta $4304
 ldx #11776
 stx $4305
 ldx #$0000
 stx $2116
 lda #$01
 sta $420b
 stz !krdy
 rep #$20
 inc !kc
 %a8()
.no
 stz $211b
 stz $211b
 lda #124
 sta $211c
 stz $211c
 sta $211d
 stz $211d
 stz $211e
 stz $211e
 rts

UpSilk:
 inc !kfr
 rep #$20
 lda !kc
 bne +
 sep #$20
 stz !bri
 rep #$20
+ ; ---- where the ball wants to go: a new place on every beat
 lda !st
 cmp #100
 bcc .move
 sec
 sbc #96
 ldx #$0000
- cmp #24
 bcc +
 sbc #24
 inx
 inx
 bra -
+ cpx #$0018
 bcc +
 ldx #$0016
+ lda .tx,x
 sta !ktx
 lda .ty,x
 sta !kty
.move ;m16
 ldx #$0000
 jsr .axis
 ldx #$0002
 jsr .axis
 ; ---- the picture follows the ball
 lda #320+51
 sta !M7+4
 lda !kx
 jsr .px
 sta !t0
 lda #320+51-128
 sec
 sbc !t0
 sta !M7
 lda #320+64
 sta !M7+6
 lda !ky
 jsr .px
 clc
 adc #320+64-104
 sta !M7+2
 %a8()
 rts
.px ;m16              ; * 42 / 4096
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 sta !t1
 cmp #$8000
 ror
 cmp #$8000
 ror
 sta !t2
 clc
 adc !t1
 sta !t1
 lda !t2
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !t1
 rts
.axis ;m16            ; a spring with a brake: v += (target - x) * 19/60 - v * 5/60, x += v / 60
 lda !ktx,x
 sec
 sbc !kx,x
 cmp #$8000
 ror
 cmp #$8000
 ror
 sta !t0
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !t0
 clc
 adc !kvx,x
 sta !t1
 lda !kvx,x
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 sta !t0
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !t0
 sta !t0
 lda !t1
 sec
 sbc !t0
 sta !kvx,x
 clc
 adc #$0020
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !kx,x
 sta !kx,x
 rts
.tx dw 4200,4200,-4200,-4200,4200,-4200,4200,0,-4200,0,4200,0
.ty dw 0,1500,0,-1200,1800,0,2100,-1900,2100,-1900,2000,-1000

SilkTask:
 jml SilkMain|$800000
