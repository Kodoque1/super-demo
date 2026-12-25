; the background half of the hair scene. data bank $7f, 16-bit registers all the way
HairTask:
 rep #$30
 phb
 pea $7f7f
 plb
 plb
 ldx #$2ffe            ; nothing in the pictures nor around them
- stz.w $0000,x
 dex
 dex
 bpl -
 phd                  ; the hair at rest around the first pose
 lda.w #$0800
 ldy #$0000
 ldx #$0000
--
 tcd
 phy
 tyx
 lda.l HaLC|$800000,x
 sta $6e
 plx
 phx
 lda.l .m,x
 tax
 ldy #$0000
- lda.l HaIX|$800000,x
 phx
 tyx
 sta $06,x
 plx
 lda.l HaIO|$800000,x
 phx
 tyx
 sta $24,x
 plx
 inx
 inx
 iny
 iny
 cpy #30
 bne -
 ply
 iny
 iny
 tdc
 clc
 adc.w #256
 cmp.w #$0800+(256*!HNG)
 bne --
 pld
 stz $c0              ; picture number
 stz $c2              ; its numbers
 lda.w #!HSTEP
 sta $6e
.f lda.w #!HSTEP
 sep #$20
 jsl CvPaceL|$800000
 phb
 lda #$80
 pha
 plb
 jsl CvWipeL|$800000
 plb
 rep #$20
 lda $c0              ; the balls that hair cannot enter
 asl
 asl
 asl
 sta $ca
 asl
 adc $ca              ; 24 bytes a picture
 tax
 ldy #$0000
- lda.l HaSph|$800000,x
 sta.w !HSPH,y
 inx
 inx
 iny
 iny
 cpy #24
 bne -
 lda $c0
 asl
 tax
 lda.l HaHo,x
 sta $c6
 txa
 clc
 adc $c0
 tax
 lda.l HaHd,x
 sta $c4
 lda.l HaHd+1,x
 xba
 and.w #$00ff
 sta $c8
 ldx $c2
 jsl HairStep|$800000
 jsl HairLight|$800000
 jsl HairPaint|$800000
 lda $c0
 cmp.w #!HPIC-1
 bcs +
 inc $c0
 lda $c2
 clc
 adc.w #18*!HNG
 sta $c2
+ sep #$20
- lda !hpend
 bne -
- lda !crdy
 bne -
 lda !cbuf+1
 sta !hup
 eor #$a0
 sta !cbuf+1
 lda #$01
 sta !hpend
 rep #$20
 jmp .f
.m dw 0*30,1*30,2*30,3*30,4*30,5*30,6*30,7*30,8*30,9*30,10*30,11*30,12*30,13*30,14*30,15*30,16*30,17*30
