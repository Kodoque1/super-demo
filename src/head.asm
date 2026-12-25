; ================================================================= 4. a real stone head, rebuilt from 67 photos: about 9000 splats, turned, lit and drawn far to near, 15 times a second.
; the renderer is generated (gen/head.py): one loop for each of the 128 directions a splat can be seen from. the picture is drawn in low memory, where the direct page can sit on every splat.
!hth = $60           ; angle for the renderer, 0-255
!hr = $62            ; 1 = picture finished
!ha = $64            ; angle 8.8
!hc = $66            ; pictures so far
!hw = $68
!hv = $6a
!hmat = $70

InHead:
 lda !t4
 bne .s1
 ldx #$0000
 stx !dst
 ldx #HeadM
 lda.b #HeadM>>16
 ldy #$4000
 jsr VramLo
 %vram(StatObj,2048,$5400)
 rts
.s1 cmp #$01
 bne .s2
 ldx #$0000           ; all characters empty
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
+ %palette(HeadPal)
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
 %hdma(6,3,$21,HeadG)
 lda #$c0
 sta !hdm
 lda #$fe
 sta !lbox
 lda #203
 sta !capy
 jsr HeadClr
 rep #$20
 stz !hr
 stz !hc
 stz !hw
 stz !hv
 lda #$3a00
 sta !ha
 xba
 and #$00ff
 sta !hth
 lda #216
 sta !irql
 lda #HeadTask
 sta !bgp
 lda #HeadUp
 sta !uph
 %a8()
 rts
.zero db 0
.tab db 8,$80,127,0,80,0,1,$80,0

HeadClr:             ; empty the drawing
 ldx #$0800
 stx $2181
 stz $2183
 ldx #$8008
 stx $4300
 ldx #InHead_zero
 stx $4302
 lda.b #InHead_zero>>16
 sta $4304
 ldx #5632
 stx $4305
 lda #$01
 sta $420b
 rts

HeadUp:
 lda !hr
 beq .no
 lda #$88             ; 64 dots a line, untangled by the video chip
 sta $2115
 ldx #$1900
 stx $4300
 ldx #$0800
 stx $4302
 stz $4304
 ldx #5632
 stx $4305
 ldx #$0000
 stx $2116
 lda #$01
 sta $420b
 rep #$20
 inc !hc
 %a8()
.no lda !hmat
 sta $211b
 lda !hmat+1
 sta $211b
 lda !hmat+2
 sta $211c
 lda !hmat+3
 sta $211c
 lda !hmat+4
 sta $211d
 lda !hmat+5
 sta $211d
 lda !hmat+6
 sta $211e
 lda !hmat+7
 sta $211e
 rts

UpHead:
 lda !hr              ; the finished picture has just gone up: wipe, turn, start the next
 beq +
 jsr HeadClr
 lda !ha+1
 sta !hth
 stz !hr
+ rep #$20
 lda !hc
 bne +
 sep #$20
 stz !bri
 rep #$20
+
 lda !ha
 clc
 adc #$00e7
 sta !ha
 ; ---- the picture floats and sways a little, 60 times a second
 lda !st
 asl
 and #$00ff
 tax
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ %asr16()
 %asr16()
 %asr16()
 %asr16()
 sta !hw
 lda #114
 sta !hmat+2          ; B
 sta !hmat+4          ; C
 lda !hw
 sta !hmat            ; A
 eor #$ffff
 inc
 sta !hmat+6          ; D
 ; screen (128,104) shows the middle of the picture: column 44 down, row 32 across
 lda #320+43
 sta !M7+4
 lda #320+43-128
 sta !M7
 lda #320+32
 sta !M7+6
 lda !hw
 %asr16()
 %asr16()
 clc
 adc #320+32-104
 sta !M7+2
 %a8()
 rts

HeadTask:
 rep #$20
.f lda #$0000
 tcd
 phb
 jsl HeadR1|$800000
 plb
 lda #$0000
 tcd
 sep #$20
 lda #$01
 sta !hr
- lda !hr
 bne -
 rep #$20
 bra .f
