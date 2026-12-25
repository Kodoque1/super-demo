; ================================================================= 12. a living face. eleven springs (nine muscles, two turns of the head) chase a list of aims 60 times a second. the drawing task adds the muscles up and moves about 700 patches of skin.
!fcp = $0800         ; springs: place, 8.8
!fcv = $0820
!fw = $70            ; muscles for the drawing task: eleven words, 128 = full
!fsy = $88           ; turn and nod, 128 = straight
!fsp = $8a
!fsq = $8c           ; how much the turn narrows
!fcx0 = $8e
!fcy0 = $90
!ft = $92
!ft2 = $94
!fst = $96           ; row of aims
!fsc = $98           ; frames left in it
!fcz = $9a
!fcr = $9c           ; lean of the head
!fcrv = $9e
UpFace:
 rep #$30
 lda !cpc
 bne +
 lda #$000c
 sta !fsc
 stz !fst
 ldy #$0014           ; start on the first aims
 ldx #$000a
- sep #$20
 lda.l FaceAim|$800000,x
 xba
 lda #$00
 rep #$20
 sta !fcp,y
 dey
 dey
 dex
 bpl -
 bra .out
+ dec !fsc
 bne +
 lda #$000c
 sta !fsc
 lda !fst
 cmp #23*16
 bcs +
 adc #$0010
 sta !fst
+ ldx !fst
 ldy #$0000
.s sep #$20
 lda.l FaceAim|$800000,x
 xba
 lda #$00
 rep #$20
 lsr                  ; half, so the difference keeps its sign
 sta !t0
 lda !fcp,y
 lsr
 eor #$ffff
 sec
 adc !t0
 cpy #$0004           ; lids, jaw, lips and eyes are quick; smile, brow and neck are slow
 beq .sl
 cpy #$0008
 beq .sl
 cpy #$0012
 bcs .sl
 %asr16()
 %asr16()
 clc
 adc !fcv,y
 sta !fcv,y
 %asr16()
 sta !fcv,y
 bra .j
.sl %asr16()
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 clc
 adc !fcv,y
 sta !fcv,y
 %asr16()
 %asr16()
 %asr16()
 eor #$ffff
 sec
 adc !fcv,y
 sta !fcv,y
.j sta !t0
 clc
 adc !fcp,y
 bcs .c
 bit !t0
 bpl .ok
 lda #$0000
 bra .ok
.c bit !t0
 bmi .ok
 lda #$ffff
.ok sta !fcp,y
 inx
 iny
 iny
 cpy #22
 bne .s
.out lda !fcp+18      ; the whole head leans and drifts a little with its turn, for this very frame
 sec
 sbc #$8000
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 eor #$ffff
 inc
 sta !ctu
 lda #118
 sta !csc
 %a8()
 rts
TkFace:
 jml FaceTask|$800000
