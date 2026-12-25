; ================================================================= 3. a stormy sea. 120 columns x 36 depths: two moving sheets of waves are added, and each column is drawn front to back, only what rises above everything nearer.
; the renderer runs in the background (sea2.asm). between its pictures the camera still moves 60 times a second: the last picture is turned, tilted and zoomed (what VR headsets call time warp).
!wa = $60            ; how far each sheet has moved, 8.8
!wb = $62
!ua = $64
!ubb = $66
!rdy = $68           ; a finished picture waits for its upload
!upb = $69           ; high byte of its address
!wph = $6a           ; frames since the last upload
!rol = $6c
!bob = $6e
!cb0 = $70           ; canvas being drawn (0 or $4000)
!zz = $72
!nn = $74
!sth = $76
!cnt = $78
!mat = $7a
; the renderer's own, in low memory and bank $7f
!sya = $1600
!sxb = $1650
!sbk = $16a0
!vcol = $7c00         ; in bank $7f
!vptr = $7c02
!vpx = $7c04
!vend = $7c06
!vbuf = $7c08

InSea:
 lda !t4
 bne .s1
 %vram(SeaObj,8192,$4000)
 %vram(StatObj,2048,$5400)
 ldx #$0000
 stx !dst
 ldx #SeaM
 lda.b #SeaM>>16
 ldy #$4000
 jmp VramLo
.s1 cmp #$01
 bne .s2
 ldx #$3c00           ; the empty characters
 stx $2116
 ldx #$1908
 stx $4300
 ldx #.zero
 stx $4302
 lda.b #.zero>>16
 sta $4304
 ldx #$0400
 stx $4305
 lda #$01
 sta $420b
 ldx #$8000           ; tables to fast-reach memory
 stx $2181
 lda #$01
 sta $2183
 ldx #$8000
 stx $4300
 ldx #SeaTab
 stx $4302
 lda.b #SeaTab>>16
 sta $4304
 ldx #27648
 stx $4305
 lda #$01
 sta $420b
 rts
.s2 cmp #$02
 beq +
 rts
+ %palette(SeaPal)
 ldx #$0000           ; empty canvas
 stx $2181
 lda #$01
 sta $2183
 ldx #$8008
 stx $4300
 ldx #.zero
 stx $4302
 lda.b #.zero>>16
 sta $4304
 ldx #$8000
 stx $4305
 lda #$01
 sta $420b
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
 %hdma(6,3,$21,SeaHz)
 lda #$c0
 sta !hdm
 lda #$ff
 sta !lbox
 lda #178
 sta !capy
 rep #$20
 stz !wa
 stz !wb
 stz !ua
 lda #$7f00
 sta !ubb
 stz !rdy
 stz !wph
 stz !cb0
 stz !rol
 stz !cnt
 lda #193
 sta !irql
 lda #SeaTask
 sta !bgp
 lda #SeaUp
 sta !uph
 %a8()
 rts
.zero db 0
.tab db 32,$80,127,0,33,0,1,$80,0

SeaUp:               ; 15 KB between the bottom and the top of the picture
 lda !rdy
 beq .no
 lda #$8c             ; the video chip untangles columns into characters
 sta $2115
 ldx #$1900
 stx $4300
 stz $4302
 lda !upb
 sta $4303
 lda #$7f
 sta $4304
 ldx #15360
 stx $4305
 ldx #$0000
 stx $2116
 lda #$01
 sta $420b
 stz !rdy
 stz !wph
 rep #$20
 inc !cnt
 %a8()
.no
 lda !mat
 sta $211b
 lda !mat+1
 sta $211b
 lda !mat+2
 sta $211c
 lda !mat+3
 sta $211c
 lda !mat+4
 sta $211d
 lda !mat+5
 sta $211d
 lda !mat+6
 sta $211e
 lda !mat+7
 sta $211e
 rts

UpSea:
 rep #$20
 lda !cnt             ; dark until the first picture is there
 bne +
 sep #$20
 stz !bri
 rep #$20
+
 lda !wa              ; the waves come towards us
 clc
 adc #174
 cmp #61440
 bcc +
 sbc #61440
+ sta !wa
 lda !wb
 clc
 adc #206
 cmp #30720
 bcc +
 sbc #30720
+ sta !wb
 lda !ua
 clc
 adc #12
 sta !ua
 lda !ubb
 sec
 sbc #29
 bpl +
 and #$7fff
+ sta !ubb
 ; ---- the boat under the camera: roll and pitch
 lda !st
 clc
 adc !st
 adc !st
 lsr
 and #$00ff
 tax
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !t0
 %asr16()
 %asr16()
 %asr16()
 sta !rol             ; about 4 degrees each way
 lda !st
 asl
 clc
 adc #40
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
 sta !bob
 ; ---- the last picture, seen from where the camera is now
 lda !wph
 and #$00ff
 cmp #$0008
 bcc +
 lda #$0008
+ sta !t1
 inc !wph
 lda #113
 sec
 sbc !t1
 sta !mat
 lda !t1
 asl
 sta !t2
 lda #248
 sec
 sbc !t2
 sta !mat+6
 lda !rol
 eor #$ffff
 inc
 sta !mat+4
 lda !rol
 %asr16()
 sta !mat+2
 lda #388
 sta !M7+4
 lda #388-145
 sta !M7
 lda #346
 sta !M7+6
 sec
 sbc !bob
 sec
 sbc #91
 sta !M7+2
 ; ---- the sky: 16 sprites behind the waves, tilted with them
 lda #$0000
 sta !nn
 lda #-129*2
 sta !zz
.col ;m16
 lda !zz              ; rise = (x - 145) * roll / 256
 cmp #$8000
 ror
 sta !mx
 lda !rol
 sta !my
 jsr Smul
 clc
 adc !bob
 adc #35
 sta !t3
 %a8()
 lda !nn
 asl
 asl
 asl
 asl
 asl
 sta !sx
 stz !sx+1
 ldx !nn
 lda .tile,x
 sta !stl
 lda .att,x
 sta !sat
 lda #$02
 sta !ssz
 lda !t3
 sta !sy
 jsr Spr
 lda !stl
 clc
 adc #$80
 sta !stl
 lda !sy
 clc
 adc #$20
 sta !sy
 jsr Spr
 rep #$20
 lda !zz
 clc
 adc #$0040
 sta !zz
 inc !nn
 lda !nn
 cmp #$0008
 bcc .col
 %a8()
 rts
.tile db 0,4,8,12,64,68,72,76
.att db $02,$04,$06,$08,$0a,$0c,$0e,$02

SeaTask:             ; background: draw, hand over, start the next one in the other half of the memory
 %a8()
.f jsl SeaR|$800000
- lda !rdy             ; the last one is still waiting for the bottom of the frame
 bne -
 lda !cb0+1
 sta !upb
 eor #$40
 sta !cb0+1
 lda #$01
 sta !rdy
 bra .f
