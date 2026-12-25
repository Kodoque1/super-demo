FaceTask:
 rep #$30
.f lda #$0002
 jsl CvPaceL|$800000
 sei                  ; one moment of all eleven springs
 ldx #$0010
- lda !fcp,x
 xba
 and #$00ff
 sta !fw,x
 dex
 dex
 bpl -
 lda !fcp+18
 xba
 and #$00ff
 sta !fsy
 lda !fcp+20
 xba
 and #$00ff
 sta !fsp
 cli
 lda !fsy             ; the part every sum shares: -50 * turn + 60 * narrowing
 sec
 sbc #$0080
 bpl +
 eor #$ffff
 inc
+ sta !ft
 xba
 ora !ft
 sei
 sta.w $4202
 nop
 nop
 nop
 nop
 lda.w $4216
 cli
 xba
 and #$00ff
 lsr
 sta !fsq             ; turn squared / 512
 lda !fsy
 ldx #50
 jsr .mul
 sta !ft2
 lda !fsq
 ldx #60
 jsr .mul
 sec
 sbc !ft2
 sta !fcx0
 lda !fsp
 ldx #50
 jsr .mul
 eor #$ffff
 inc
 sta !fcy0
 jsl FaceMix|$800000
 jsl FaceBend|$800000
 jsl CvWipeL|$800000
 lda !cbuf            ; the two pictures are $6000 apart: the starting addresses are for the first
 phb
 pea $7f7f
 plb
 plb
 cmp #$3000
 bne .b
 jsl Face0|$800000
 bra .s
.b jsl FaceB|$800000
.s plb
 jsl CvShowL|$800000
 jmp .f
.mul ;m16              ; A (byte) * X (byte)
 stx !ft
 xba
 ora !ft
 sei
 sta.w $4202
 nop
 nop
 nop
 nop
 lda.w $4216
 cli
 rts
FaceB: ;m16             ; for the second picture every turn sum is $6000 higher
 ldx.w #!FNA*2-2
- lda $c800,x
 clc
 adc #$6000
 sta $c800,x
 dex
 dex
 bpl -
 jml Face0|$800000
