; the renderer of the sea. runs in bank $e3
SeaR:
 rep #$30
 ldx.w #$0000
.j lda.b !wa
 cpx.w #!NFINE*2
 bcc .fine
 lsr
 xba
 and.w #$00ff
 clc
 adc.l SeaZa,x
 cmp.w #120
 bcc +
 sbc.w #120
+ clc
 adc.w #$0004
 xba                  ; row * 256
 sta.w !sya,x
 lda.b !ua
 lsr
 xba
 and.w #$007f
 asl
 ora.w !sya,x
 sta.w !sya,x
 lda.l SeaBa,x
 bra .bank
.fine xba
 and.w #$00ff
 clc
 adc.l SeaZa,x
 cmp.w #240
 bcc +
 sbc.w #240
+ ldy.w #$00bc
- cmp.w #60
 bcc +
 sbc.w #60
 iny
 bra -
+ inc
 xba
 asl                  ; row * 512
 sta.w !sya,x
 lda.b !ua
 xba
 and.w #$00ff
 asl
 clc
 adc.w !sya,x
 sta.w !sya,x
 tya
.bank pha
 txa
 lsr
 tay
 pla
 sep #$20
 sta.w !sbk,y
 rep #$20
 lda.b !wb
 xba
 and.w #$00ff
 clc
 adc.l SeaZb,x
 cmp.w #120
 bcc +
 sbc.w #120
+ clc
 adc.w #$0004
 xba
 sta.w !sxb,x
 lda.b !ubb
 xba
 and.w #$007f
 asl
 ora.w !sxb,x
 sta.w !sxb,x
 inx
 inx
 cpx.w #!NJ*2
 beq +
 jmp .j
+
 ; ---- three groups of 40 columns
 jsl SeaP10|$800000
 ldx.w #$0000
 jsr SeaCols
 jsl SeaP11|$800000
 ldx.w #40
 jsr SeaCols
 jsl SeaP12|$800000
 ldx.w #80
 jsr SeaCols
 sep #$20
 rtl
SeaCols:             ; X = first column
 phb
 pea.w $7f7f
 plb
 plb
 stx.w !vcol
 txa
 clc
 adc.w #40
 sta.w !vend
 lda.w !vcol          ; canvas + column * 128
 xba
 lsr
 clc
 adc.b !cb0
 sta.w !vptr
 lda.b !cb0           ; which list of old skylines
 beq +
 lda.w #$0080
+ clc
 adc.w !vcol
 sta.w !vpx
 phd
.c lda.w !vcol
 asl
 tax
 lda.l SeaCell|$800000,x
 tcd
 lda.w !vptr
 jsr (SeaCol,x)
 rep #$30
 lda.w !vptr
 clc
 adc.w #$0080
 sta.w !vptr
 inc.w !vpx
 inc.w !vcol
 lda.w !vcol
 cmp.w !vend
 bcc .c
 pld
 plb
 rts
