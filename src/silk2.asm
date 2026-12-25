; the silk, in the background: network, unfolding, drawing
SilkMain:
 rep #$30
.f
- lda.b !kfr           ; a step of the simulation is 4 frames long
 and.w #$00ff
 cmp.w #$0004
 bcc -
 sep #$20
 lda.b !kfr
 sec
 sbc.b #$04
 cmp.b #$04
 bcc +
 lda.b #$03
+ sta.b !kfr
 rep #$20
 ; ---- what the network sees: shape, speed of the shape, speed of the ball a step ago and now. all as rows of the multiplication table
 ldx.w #$001e
.i lda.w !kz,x
 eor.w #$8000
 and.w #$ff00
 lsr
 sta.b $80,x
 lda.w !kz,x
 sec
 sbc.w !kp,x
 sta.w $17a0,x
 pha
 lda.l SilkSh|$800000,x
 lsr
 pla
 bcc .s4
 clc
 adc.w #4096
 bmi .lo
 cmp.w #8192
 bcs .hi
 asl
 asl
 bra .cv
.s4 clc
 adc.w #2048
 bmi .lo
 cmp.w #4096
 bcs .hi
 asl
 asl
 asl
.cv and.w #$ff80
 bra .sv
.lo lda.w #$0000
 bra .sv
.hi lda.w #$7f80
.sv sta.b $a0,x
 dex
 dex
 bpl .i
 lda.w !ku
 sta.b $c0
 lda.w !ku+2
 sta.b $c2
 lda.b !kvx           ; / 384 * 128
 jsr .q
 sta.w $17e0
 jsr .q
 sta.w $17e2
 jsr .q
 clc
 adc.w $17e0
 clc
 adc.w $17e2
 clc
 adc.w #$4000
 and.w #$ff80
 sta.b $c4
 sta.w !ku
 lda.b !kvy           ; / 217.6 * 128
 cmp.w #$8000
 ror
 sta.w $17e0
 jsr .q
 cmp.w #$8000
 ror
 sta.w $17e2
 cmp.w #$8000
 ror
 clc
 adc.w $17e0
 clc
 adc.w $17e2
 clc
 adc.w #$4000
 and.w #$ff80
 sta.b $c6
 sta.w !ku+2
 jsl SilkNet|$800000
 ldx.w #$001e         ; next = now + 7/8 of the last change + what the network says
.o lda.w $17a0,x
 cmp.w #$8000
 ror
 cmp.w #$8000
 ror
 cmp.w #$8000
 ror
 eor.w #$ffff
 sec
 adc.w $17a0,x
 clc
 adc.w !kz,x
 sta.w $17e0
 lda.l SilkSh|$800000,x
 tay
 lda.w !so,x
- cmp.w #$8000
 ror
 dey
 bne -
 clc
 adc.w $17e0
 tay
 lda.w !kz,x
 sta.w !kp,x
 tya
 sta.w !kz,x
 eor.w #$8000
 and.w #$ff00
 lsr
 sta.b $80,x
 dex
 dex
 bpl .o
 jsl SilkD0|$800000
 jsl SilkD1|$800000
 jsl SilkS|$800000
 ; ---- wipe, in small bites so the interrupt is never late
 sep #$20
 stz.w $2181
 lda.b !cbf
 sta.w $2182
 lda.b #$01
 sta.w $2183
 ldx.w #$8008
 stx.w $4310
 ldx.w #InSilk_zero
 stx.w $4312
 stz.w $4314
 ldy.w #23
- ldx.w #512
 stx.w $4315
 lda.b #$02
 sta.w $420b
 dey
 bne -
 lda.b !cbf
 rep #$20
 bne .b1
 jsl SilkR0|$800000
 bra .done
.b1 jsl SilkR1|$800000
.done sep #$20
- lda.b !krdy
 bne -
 lda.b !cbf
 sta.b !kup
 eor.b #$40
 sta.b !cbf
 lda.b #$01
 sta.b !krdy
 rep #$20
 jmp .f
.q cmp.w #$8000
 ror
 cmp.w #$8000
 ror
 rts
