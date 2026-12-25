; ================================================================= 2. a marble head, lit live. every pixel belongs to one of 236 "ways of answering to a lamp", learned from a path tracer.
; each frame, each of the 236 looks up how bright it is for where the two lamps are now, and the two coloured answers add up. shadows, polish and bounced light come along for free.
!la = $60            ; lamp angles, 8.8 (128 steps a turn)
!lb = $62
!ra = $64            ; pointers to the row of answers, 24 bit
!rb = $67
!sa = $6a            ; strength 0-7
!sbb = $6b
!ca = $6c            ; colours, ramp set
!cb = $6e
!lp = $70

InStat:
 lda !t4
 bne .s1
 %vram(StatT,28672,$0000)
 rts
.s1 cmp #$01
 bne .s2
 %vram(StatT2,28672,$3800)
 rts
.s2 cmp #$02
 beq +
 rts
+ %vram(StatM,2048,$7000)
 %vram(StatObj,6144,$7400)
 lda #$03
 sta $2105
 lda #$70
 sta $2107
 stz $210b
 lda #$23             ; 8x8 and 32x32 sprites
 sta $2101
 lda #$02             ; lamps add their light to the picture
 sta $2130
 lda #$10
 sta $2131
 lda #$11
 sta $212c
 lda #$01
 sta $212d
 stz $2123
 lda #$02             ; and vanish behind the head: window 1 follows its outline
 sta $2125
 stz $212b
 lda #$10
 sta $212e
 stz $212f
 %hdma(3,1,$26,StatW)
 lda #$08
 sta !hdm
 rep #$20
 stz !M7
 lda #$ffff
 sta !M7+2
 stz !M7+4
 stz !M7+6
 lda #44*256
 sta !la
 stz !lb
 ldx #$01fe
- stz !PAL,x
 dex
 dex
 bpl -
 lda #$7fff
 sta !PAL+$102
 lda #$5ef7
 sta !PAL+$104
 stz !PAL+$106
 %a8()
 lda #$01
 sta !pdirty
 rts

UpStat:
 ; ---- the lamps: first one alone, from behind the head to its face; then two, opposite ways
 rep #$20
 lda !st
 cmp #96
 lda #$00d8
 bcc +
 lda #$0180
+ clc
 adc !la
 sta !la
 lda #24*256
 sec
 sbc !la
 sta !lb
 %a8()
 ; ---- strength: a kick of light on every beat
 lda !sb
- cmp #24
 bcc +
 sbc #24
 bra -
+ lsr
 lsr
 cmp #$03
 bcc +
 lda #$02
+ eor #$07
 sta !sa
 sta !sbb
 rep #$20
 lda !st
 cmp #96
 bcs .duo
 stz !ca
 lda #$0001
 sta !cb
 %a8()
 stz !sbb
 lda !st
 lsr
 lsr
 cmp #$08
 bcs .cd
 sta !sa
 bra .cd
.duo ;m16
 ldx #$0001
 ldy #$0002
 lda !st
 cmp #192
 bcc +
 ldx #$0003
 ldy #$0004
+ stx !ca
 sty !cb
 %a8()
.cd ;m8
 jsr Ramps
 jsr Relight
 lda !la+1
 ldx #$0000
 jsr Lamp
 rep #$20
 lda !st
 cmp #96
 %a8()
 bcc +
 lda !lb+1
 ldx #$0002
 jmp Lamp
+ rts

; the two colour ramps of this frame go to low memory: 64 steps each. the second is black while there is one lamp
Ramps:
 rep #$20
 lda !ca
 ldx !sa
 jsr .at
 ldy #$0000
- lda.l StatR,x
 sta !SCR,y
 inx
 inx
 iny
 iny
 cpy #$0080
 bne -
 lda !st
 cmp #96
 bcc .off
 lda !cb
 jsr .at
 ldy #$0000
- lda.l StatR,x
 sta !SCR+$80,y
 inx
 inx
 iny
 iny
 cpy #$0080
 bne -
 bra .orbs
.off ;m16
 ldx #$007e
- stz !SCR+$80,x
 dex
 dex
 bpl -
.orbs ;m16
 ldx #$0000           ; the glow around each lamp has its colour
 ldy #$0000
- lda !SCR,y
 sta !PAL+$180,x
 lda !SCR+$80,y
 sta !PAL+$1a0,x
 tya
 clc
 adc #$0012
 tay
 inx
 inx
 cpx #$0010
 bne -
 %a8()
 lda #$01
 sta !pdirty
 rts
.at ;m16
 asl                  ; (colour * 8 + strength) * 128
 asl
 asl
 sta !t0
 lda !sa
 and #$0007
 ora !t0
 xba
 lsr
 tax
 rts

Relight:
 lda !la+1
 ldx #!ra
 jsr .row
 lda !lb+1
 ldx #!rb
 jsr .row
 rep #$20
 ldy #$01fe
.l lda [!ra],y        ; how brightly this way of answering takes lamp one
 tax
 lda !SCR,x
 sta !lp
 lda [!rb],y          ; and lamp two
 tax
 lda !SCR+$80,x
 clc
 adc !lp
 cpy #$0100
 bcc .put
 cpy #$0108
 bcc .no
 cpy #$0180
 bcc .put
 cpy #$0190
 bcc .no
 cpy #$01a0
 bcc .put
 cpy #$01b0
 bcc .no
.put sta !PAL,y
.no dey
 dey
 bpl .l
 %a8()
 rts
.row                  ; A = lamp position, X = pointer to fill
 and #$7f
 cmp #$40
 pha
 lda.b #StatL>>16
 adc #$00
 sta $02,x
 pla
 and #$3f             ; 512 bytes a row, from $8000
 asl
 ora #$80
 sta $01,x
 stz $00,x
 rts

; A = position, X = 0 or 2: which
Lamp:
 stx !t2
 rep #$20
 and #$007f
 tax
 stx !t0
 asl
 tax
 lda LampX,x
 sta !sx
 %a8()
 ldx !t0
 lda LampV,x
 beq .x
 lda LampY,x
 ldx !oi
 sta !OAM+1,x
 lda !sx
 sta !OAM,x
 lda #$80
 sta !OAM+2,x
 lda !t2
 clc
 adc #$39
 sta !OAM+3,x
 lda !sx+1
 and #$01
 ora #$02
 ldx !on
 sta !OHI,x
 inx
 stx !on
 ldx !oi
 inx
 inx
 inx
 inx
 stx !oi
.x rts
