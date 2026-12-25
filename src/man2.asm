; the man, drawn in the background: his 13 points, turned with the camera; 15 lit capsules from far to near
ManMain:
 rep #$30
 stz.b !buf
.f ; ---- a still of his places, all from the same moment, turned with the camera (man_look.asm)
 phb
 pea.w $fbfb
 plb
 plb
 sei
 lda.b !pg
 sec
 sbc.w #!Q
 tax
 lda.w #!Q
 tcd
 jsl ManLookL|$800000
 lda.w #$0000
 tcd
 plb
 lda.w !Q+2
 sta.b !hy2
 ; ---- how far up does he reach this time?
 lda.w #$7fff
 ldx.w #!RJ*2-2
- cmp.w !sys,x
 bcc +
 lda.w !sys,x
+ dex
 dex
 bpl -
 xba
 and.w #$00ff
 sec
 sbc.w #$000a
 bpl +
 lda.w #$0000
+ xba
 lsr
 sta.b !top            ; first row, * 128
 ; ---- wipe what this buffer's last picture covered
 lda.b !buf
 xba
 lsr
 lsr
 lsr
 lsr
 lsr
 and.w #$0002
 tay
 lda.w !tops,y
 sta.b !tt
 lda.b !top
 sta.w !tops,y
 lda.w #12800
 sec
 sbc.b !tt
 sta.b !lp
 sei
 lda.b !tt
 clc
 adc.b !buf
 sta.w $2181
 sep #$20
 lda.b #$01
 sta.w $2183
 cli
 ldx.w #$8008
 stx.w $4310
 ldx.w #InMan_zero
 stx.w $4312
 stz.w $4314
 ldx.w #640
- stx.w $4315
 lda.b #$02
 sta.w $420b
 rep #$20
 lda.b !lp
 sec
 sbc.w #640
 sta.b !lp
 beq +
 bcc +
 cmp.w #640
 bcs ++
 tax
 sep #$20
 bra -
++ sep #$20
 bra -
+ rep #$20
 ; ---- far to near. the order of the last picture is nearly right already
 ldx.w #$0000
.k stx.b !lp
 lda.w !ord,x
 sta.b !prt
 tax
 lda.l ManPA|$800000,x
 tay
 lda.w !dps,y
 sta.b !tt
 lda.l ManPB|$800000,x
 tay
 lda.w !dps,y
 clc
 adc.b !tt
 clc
 adc.l ManBi|$800000,x
 eor.w #$8000
 sta.b !tt
 ldy.b !lp
.ins beq .put
 lda.w !key-2,y
 cmp.b !tt
 bcc .put
 sta.w !key,y
 lda.w !ord-2,y
 sta.w !ord,y
 dey
 dey
 bra .ins
.put lda.b !tt
 sta.w !key,y
 lda.b !prt
 sta.w !ord,y
 ldx.b !lp
 inx
 inx
 cpx.w #!RP*2
 bcc .k
 ldx.w #$0000
.d stx.b !lp
 lda.w !ord,x
 sta.b !prt
 tax
 lda.l ManPB|$800000,x
 tay
 lda.w !sxs,y
 sta.b !x1
 lda.w !sys,y
 sta.b !y1
 lda.w !dps,y
 sta.b !d1
 lda.l ManPA|$800000,x
 tay
 lda.w !sxs,y
 sta.b !x0
 lda.w !sys,y
 sta.b !y0
 lda.w !dps,y
 sta.b !d0
 lda.l ManR0|$800000,x
 sta.b !r0
 lda.l ManR1|$800000,x
 sta.b !r1
 jsr Limb
 ldx.b !lp
 inx
 inx
 cpx.w #!RP*2
 bcc .d
 sep #$20
- lda.b !rrdy
 bne -
 rep #$20              ; the shadow and the height belong to this picture: they go with it
 lda.b !buf
 bit.w #$4000
 beq +
 lda.w #$0080
 bra ++
+ lda.w #$0000
++ sta.b !tt
 tay
 lda.b !hy2
 sta.w !UX+$78,y
 lda.b !air2
 sta.w !UX+$7a,y
 ldx.w #$0000
- lda.w !uxs,x
 sta.w !UX,y
 lda.w !uys,x
 sta.w !UX+$28,y
 inx
 inx
 iny
 iny
 cpx.w #30
 bne -
 sep #$20
 ldx.b !top
 stx.b !utp
 lda.b !buf+1
 sta.b !rup
 eor.b #$40
 sta.b !buf+1
 lda.b #$01
 sta.b !rrdy
 rep #$20
 jmp .f
; A = m0 * m1 >> 8, m1 in -127..127. the interrupt uses the same multiplier, so it has to wait
Mul:
 lda.b !m0
 eor.b !m1
 sta.b !ms_
 lda.b !m0
 bpl +
 eor.w #$ffff
 inc
 sta.b !m0
+ lda.b !m1
 bpl +
 eor.w #$ffff
 inc
 sta.b !m1
+ sep #$20
 sei
 lda.b !m1
 sta.w $4202
 lda.b !m0
 sta.w $4203
 nop
 nop
 lda.b !m0+1
 ldx.w $4216
 sta.w $4203
 rep #$20
 txa
 xba
 and.w #$00ff
 clc
 adc.w $4216
 cli
 bit.b !ms_
 bpl +
 eor.w #$ffff
 inc
+ rts

; A = A / n, signed, A in 1/256
Div:
 sta.b !m0
 bpl +
 eor.w #$ffff
 inc
+ sei
 sta.w $4204
 sep #$20
 lda.b !n
 sta.w $4206
 rep #$20
 nop
 nop
 nop
 nop
 nop
 nop
 lda.w $4214
 cli
 bit.b !m0
 bpl +
 eor.w #$ffff
 inc
+ rts

Swap:
 ldx.b !x0
 ldy.b !x1
 stx.b !x1
 sty.b !x0
 ldx.b !y0
 ldy.b !y1
 stx.b !y1
 sty.b !y0
 ldx.b !r0
 ldy.b !r1
 stx.b !r1
 sty.b !r0
 ldx.b !d0
 ldy.b !d1
 stx.b !d1
 sty.b !d0
 rts

Limb:
 lda.b !y1
 sec
 sbc.b !y0
 bpl +
 eor.w #$ffff
 inc
+ sta.b !tt
 lda.b !x1
 sec
 sbc.b !x0
 bpl +
 eor.w #$ffff
 inc
+ cmp.b !tt
 bcc .up
 jmp .lie
 ; ================ more upright than lying: row by row
.up lda.b !y1
 cmp.b !y0
 bcs +
 jsr Swap
+ lda.b !y0+1
 and.w #$00ff
 sta.b !tt
 lda.b !y1+1
 and.w #$00ff
 sec
 sbc.b !tt
 bne +
 inc
+ sta.b !n
 lda.b !x1
 sec
 sbc.b !x0
 jsr Div
 sta.b !sl
 jsr Setup
 lda.l ManSh|$800000,x
 ldx.b !mtl
 clc
 adc.l ManBH|$800000,x
 sta.b !bas
 lda.l ManKH|$800000,x
 phb
 sep #$20
 pha
 plb
 rep #$20
 lda.b !dw             ; the left edge is a line too: middle minus half the width
 cmp.w #$8000
 ror
 eor.w #$ffff
 sec
 adc.b !sl
 sta.b !tt
 xba
 and.w #$ff00
 sta.b !dfr
 lda.b !tt
 xba
 and.w #$00ff
 cmp.w #$0080
 bcc +
 ora.w #$ff00
+ clc
 adc.w #128
 sta.b !dad
 lda.b !wd
 lsr
 eor.w #$ffff
 sec
 adc.b !x0
 sta.b !tt
 xba
 and.w #$ff00
 sta.b !fra
 lda.b !y0+1
 and.w #$00ff
 xba
 lsr
 clc
 adc.b !buf
 sta.b !adr
 lda.b !tt
 xba
 and.w #$00ff
 clc
 adc.b !adr
 sta.b !adr
 ; round end, body in stretches of equal width, round end
 lda.b !w0
 lsr
 clc
 adc.b !adr
 sta.b !cad
 ldy.b !bas
 lda.b !w0
 asl
 tax
 jsr (ManCapT,x)
 jsr Stretch
.u1 jsr Piece
 lda.b !w0
 asl
 tax
 jsr (ManRowH,x)
 jsr Next
 bne .u1
 lda.b !w1
 lsr
 clc
 adc.b !adr
 sta.b !cad
 lda.b !w1
 asl
 tax
 jsr (ManCapB,x)
 plb
 rts
 ; ================ more lying than upright: two columns at a time
.lie lda.b !x1
 cmp.b !x0
 bcs +
 jsr Swap
+ lda.b !x0+1
 and.w #$00ff
 sta.b !tt
 lda.b !x1+1
 and.w #$00ff
 sec
 sbc.b !tt
 bne +
 inc
+ sta.b !n
 lda.b !y1
 sec
 sbc.b !y0
 jsr Div
 sta.b !sl
 jsr Setup
 lda.l ManSv|$800000,x
 ldx.b !mtl
 clc
 adc.l ManBV|$800000,x
 sta.b !bas
 lda.l ManKV|$800000,x
 phb
 sep #$20
 pha
 plb
 rep #$20
 lda.b !dw
 cmp.w #$8000
 ror
 eor.w #$ffff
 sec
 adc.b !sl
 asl
 sta.b !dfr
 lda.b !wd
 lsr
 eor.w #$ffff
 sec
 adc.b !y0
 sta.b !fra
 lda.b !x0+1
 and.w #$00ff
 clc
 adc.b !buf
 sta.b !dad            ; column
 lda.b !w0             ; left end, around the middle of the first column
 lsr
 xba
 clc
 adc.b !fra
 and.w #$ff00
 lsr
 clc
 adc.b !dad
 sta.b !cad
 ldy.b !bas
 lda.b !w0
 asl
 tax
 jsr (ManCapL,x)
 lsr.b !n
 jsr Stretch
.l1 jsr Piece
 lda.b !w0
 asl
 tax
 jsr (ManRowV,x)
 jsr Next
 bne .l1
 lda.b !w1
 lsr
 xba
 clc
 adc.b !fra
 and.w #$ff00
 lsr
 clc
 adc.b !dad
 sta.b !cad
 lda.b !w1
 asl
 tax
 jsr (ManCapR,x)
 plb
 rts

; n + 1 rows go from width w0 to w1: one stretch for every width in between
Stretch:
 inc.b !n
 lda.w #$0001
 sta.b !dir
 lda.b !w1
 sec
 sbc.b !w0
 bpl +
 eor.w #$ffff
 inc
 ldx.w #$ffff
 stx.b !dir
+ sta.b !seg            ; stretches still to come after this one
 cmp.b !n              ; never more stretches than rows
 bcc +
 lda.b !n
 dec
 sta.b !seg
+ rts
Piece:                 ; rows left / stretches left
 lda.b !seg
 bne +
 lda.b !n
 sta.b !cn
 rts
+ xba
 lsr
 lsr
 clc
 adc.b !n
 tax
 lda.l ManQt|$800000,x
 and.w #$00ff
 sta.b !cn
 eor.w #$ffff
 sec
 adc.b !n
 sta.b !n
 rts
Next:
 lda.b !w0
 clc
 adc.b !dir
 sta.b !w0
 dec.b !seg
 bmi +
 lda.w #$0001
 rts
+ lda.w #$0000
 rts

; widths along the limb (thicker when it leans), and which of the 45 lit profiles fits its direction. leaves the profile's index in X, material in mt
Setup:
 lda.b !sl
 bpl +
 eor.w #$ffff
 inc
+ lsr
 lsr
 lsr
 lsr
 asl
 and.w #$003e
 tax
 lda.l ManSec|$800000,x
 sta.b !px
 sta.b !m1
 lda.b !r0
 sta.b !m0
 jsr Mul
 sta.b !wd
 lda.b !px
 sta.b !m1
 lda.b !r1
 sta.b !m0
 jsr Mul
 sta.b !w1
 sec
 sbc.b !wd
 jsr Div
 sta.b !dw
 lda.b !w1
 jsr .wi
 sta.b !w1
 lda.b !wd
 jsr .wi
 sta.b !w0
 ldx.b !prt
 lda.l ManMt|$800000,x
 sta.b !mtl
 lda.b !sl             ; slope -1..1 -> 0..8
 clc
 adc.w #288
 bpl +
 lda.w #$0000
+ lsr
 lsr
 lsr
 lsr
 lsr
 lsr
 cmp.w #$0009
 bcc +
 lda.w #$0008
+ sta.b !tt
 asl
 asl
 adc.b !tt
 asl
 sta.b !tt
 lda.b !d1             ; tilt towards us
 sec
 sbc.b !d0
 xba
 and.w #$00ff
 clc
 adc.w #$0040
 lsr
 and.w #$003e
 sta.b !m0
 lda.b !prt
 asl
 asl
 asl
 asl
 asl
 clc
 adc.b !m0
 tax
 lda.l ManAz|$800000,x
 clc
 adc.b !tt
 tax
 rts
.wi clc                ; rounded, 2-17, times 12: the row of end caps
 adc.w #$0080
 xba
 and.w #$00ff
 cmp.w #$0012
 bcc +
 lda.w #$0011
+ cmp.w #$0002
 bcs +
 lda.w #$0002
+ rts
