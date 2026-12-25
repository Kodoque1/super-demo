; the background half of the wine scene. data bank $7f, 16-bit registers all the way
macro w7f(label,to,len)
 ldx #<label>
 lda.w #<label>>>16
 ldy #<to>
 sty !T5
 ldy #<len>
 jsr WDma
endmacro
!T5 = $c6
!wpend = $c8         ; a picture waits for its moment
!wsince = $ca        ; frames since the last one went out
!wup = $cc
WineTask:
 rep #$30
 phb
 pea $7f7f
 plb
 plb
 ldx #$0000
- stz.w $0000,x
 stz.w $3000,x
 stz.w $9000,x
 inx
 inx
 cpx #$2c00
 bne -
 %w7f(WineSq,!wSB,WineSqE-WineSq)
 %w7f(WineBody,$5c00,11264)
 %w7f(WineBody,$bc00,11264)
 ldx #$00f0            ; the wine as it stands when the scene opens: the hand has been swirling it for a while
- lda.l WineIH,x
 sta.l $7e0000+!wDEP,x
 lda.l WineIU,x
 sta.w !wUA,x
 lda.l WineIW,x
 sta.w !wWA,x
 lda.l WineIL,x
 sta.w !wLP,x
 dex
 dex
 bpl -
 ldx #$0052
 lda.w #$7fff
- sta.w $1ff0,x
 lda.w #$4000
 sta.w $20b0,x
 lda.w #$7fff
 dex
 dex
 bpl -
 stz $ae              ; picture number
 stz $c4
 stz $6c              ; place in the list of forces
 lda.w #!WSTEP
 sta $6e
.f lda $ae             ; five and six frames in turn: eleven pictures in a second
 and.w #$0001
 clc
 adc.w #!WSTEP
 sep #$20
 jsl CvPaceL|$800000
 rep #$20
 lda $6c
 jsl WineStep|$800000
 lda $6c
 clc
 adc.w #4
 jsl WineStep|$800000
 lda $6c
 clc
 adc.w #8
 sta $6c
 jsl WdCamera|$800000
 jsl WdRows|$800000
 jsl WdSpray|$800000
 jsl WdPic|$800000
 jsr .show
 bra .f
.show                 ; the interrupt sends the picture when its time has come
 sep #$20
- lda !wpend
 bne -
- lda !crdy
 bne -
 lda !cbuf+1
 sta !wup
 eor #$a0
 sta !cbuf+1
 lda #$01
 sta !wpend
 rep #$20
 rts
WDma: ;m16            ; X = source, A = bank, !T5 = place in bank $7f, Y = length; 512 bytes at a time
 sep #$20
 sta.l $004314
 lda #$00
 sta.l $004310
 lda #$80
 sta.l $004311
 rep #$20
 txa
 sta.l $004312
 lda !T5
 sta.l $002181
 sep #$20
 lda #$01
 sta.l $002183
 rep #$20
 tya
- cmp.w #512
 bcc +
 pha
 lda.w #512
 sta.l $004315
 sep #$20
 lda #$02
 sta.l $00420b
 rep #$20
 pla
 sec
 sbc.w #512
 bra -
+ cmp.w #0
 beq +
 sta.l $004315
 sep #$20
 lda #$02
 sta.l $00420b
 rep #$20
+ rts
