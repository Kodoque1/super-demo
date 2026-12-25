; ================================================================= 7. the stone head as thousands of loose pieces. 128 bodies are pushed, dragged, pulled down, swirled and finally drawn home, all live; every piece rides on two of them.
!bx = $0800
!by = $0900
!bvx = $0a00
!bvy = $0b00
!bph = $70           ; 0 whole, 1 flying, 2 coming home
!bq = $72
!br = $74
!bz = $76
UpBlast:
 jsr Finale            ; three hits on the last bar, then dark
 rep #$20
 lda !st
 cmp #48
 bcc .rest
 cmp #168
 bcs .home
 lda #$0001
 bra .ph
.home lda #$0002
.ph sta !bph
 lda !st
 cmp #60
 bcs .rest
 sbc #47              ; the blast shakes the camera and pushes it back
 eor #$ffff
 clc
 adc #13
 sta !t0
 lda !fr
 and #$0001
 beq +
 lda !t0
 bra ++
+ lda !t0
 eor #$ffff
 inc
++ clc
 adc #128
 sta !csx
 bra .z
.rest lda #128
 sta !csx
.z lda !st             ; and the picture jumps forward on each of them
 sec
 sbc #288
 bmi .zz
 cmp #72
 bcs .zz
- cmp #24
 bcc +
 sbc #24
 bra -
+ cmp #16
 bcc +
 lda #16
+ clc
 adc #112
 sta !csc
 bra .zq
.zz lda #128
 sta !csc
.zq %a8()
 rts

TkBlast:
 rep #$30
.f lda #$0003
 jsr CvPace
 lda !bph
 beq .draw
 cmp !bz
 beq .move
 sta !bz
 cmp #$0001
 bne .move
 ldx #$00fe           ; the charge goes off
- lda BlVx,x
 sta !bvx,x
 lda BlVy,x
 sta !bvy,x
 dex
 dex
 bpl -
.move ldx #$00fe
 lda !bph
 cmp #$0002
 beq .back
.m lda !by,x           ; around: a = turn(place) / 64, and drag
 clc
 adc BlHy,x
 jsr .sh6
 sta !bq
 lda !bvx,x
 jsr .sh4
 clc
 adc !bq
 sta !bq
 lda !bvx,x
 sec
 sbc !bq
 sta !bvx,x
 clc
 adc !bx,x
 jsr .cx
 sta !bx,x
 lda !bx,x
 clc
 adc BlHx,x
 jsr .sh6
 sta !bq
 lda !bvy,x
 jsr .sh4
 sta !br
 lda !bvy,x
 clc
 adc !bq
 sec
 sbc !br
 clc
 adc #$0008
 sta !bvy,x
 clc
 adc !by,x
 jsr .cy
 sta !by,x
 dex
 dex
 bpl .m
 bra .draw
.back                 ; a spring home, with a brake
 lda !bx,x
 jsr .sh4
 asl
 sta !bq
 lda !bvx,x
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !bq
 sta !bq
 lda !bvx,x
 sec
 sbc !bq
 sta !bvx,x
 clc
 adc !bx,x
 jsr .cx
 sta !bx,x
 lda !by,x
 jsr .sh4
 asl
 sta !bq
 lda !bvy,x
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !bq
 sta !bq
 lda !bvy,x
 sec
 sbc !bq
 sta !bvy,x
 clc
 adc !by,x
 jsr .cy
 sta !by,x
 dex
 dex
 bpl .back
.draw                 ; place of every body -> offset into the picture, always positive
 ldx #$00fe
- lda !by,x
 clc
 adc #$0080
 and #$ff00
 cmp #$8000
 ror
 sta !bq
 lda !bx,x
 clc
 adc #$0080
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ clc
 adc !bq
 clc
 adc #!BLB
 sta $0c00,x
 dex
 dex
 bpl -
 lda !cbuf
 sec
 sbc #$3000
 beq +
 ldx #$007e            ; the other half of the memory
- lda $0c00,x
 clc
 adc #$6000
 sta $0c00,x
 dex
 dex
 bpl -
+ jsr CvWipe
 jsl Blast0|$800000
 jsr CvShow
 jmp .f
.sh6 ;m16
 cmp #$8000
 ror
 cmp #$8000
 ror
.sh4 ;m16
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 rts
.cx ;m16
 cmp #$8000
 bcs +
 cmp #$1500
 bcc ++
 lda #$1500
++ rts
+ cmp #$eb00
 bcs ++
 lda #$eb00
++ rts
.cy ;m16
 cmp #$8000
 bcs +
 cmp #$2a00
 bcc ++
 lda #$2a00
++ rts
+ cmp #$d600
 bcs ++
 lda #$d600
++ rts
