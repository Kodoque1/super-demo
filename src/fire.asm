; ================================================================= 10. fire. sixteen whirls are carried by the flow they make together: their spin goes onto a 16 x 11 grid, a Poisson equation gives the stream, and the stream moves
; every point of the picture, 8 x 8 at a time. the fire is nothing but its own past picture, moved, with new flame at the bottom; the palette turns age into flame, then smoke.
!psi = $0800         ; 18 x 13 words, borders stay 0
!omg = $0a00
!fvx = $0c00         ; whirls: place (1/256 pixel) and spin
!fvy = $0c20
!fvg = $0c40
!fdx = $70
!fix = $72
!fnow = $74          ; clock of the flames, 0-127
!frn = $76
!fold = $78
!fnew = $7a
!fcy = $7c
!fcx = $7e
!fbx = $80           ; ball
!fby = $82
!fpx = $84
!fnx = $86
!fk = $88
!fbc = $8a           ; its cell
!fer = $8c
!fdi = $8e
!fph = $90           ; the flicker
!ffp = $92           ; and which tongues burn in front
!fbx8 = $94          ; ball, 1/256 dot
!fby8 = $96
!flx = $98           ; where it was at the last picture
!fly = $9a
!fhu = $9c           ; half its speed, across and down
!fhv = $9e
!ffl = $a0           ; the list of blocks that hold anything
!FCOOL = 2           ; years a flame ages at the ball
!FFRONT = 11
!FSHED = $0300
!fsr = $0c60         ; spin of the rising gas, 16 columns
!fpt = $0c80         ; age at the foot, 24 pairs of dots
!fnt = $0cb0         ; flicker, 64
UpFire:              ; 60 times a second: the ball on its swing, and two layers from one picture: what burns behind the ball and what burns in front of it
 lda #$40
 sta $2133
 lda #$12
 sta $212c
 lda #$10
 sta $212d
 lda #$02             ; flames in front add their light to the ball
 sta $2130
 sta $2131
 lda #108             ; close enough to lose the foot of the fire below the frame
 sta !csc
 lda #128
 sta !csy
 rep #$20
 lda !st
 asl
 asl
 asl
 tax
 lda.l FireP|$800000,x
 sta !fbx8
 xba
 and #$00ff
 sta !fbx
 lda.l FireP+2|$800000,x
 sta !fby8
 xba
 and #$00ff
 sta !fby
 lda.l FireP+4|$800000,x
 sta !t0              ; corner of the ball on screen, x and y
 lda.w #!FTN-1
 clc
 adc !on
 tay
 lda #$0000
 sep #$20
- sta !OHI,y
 dey
 cpy !on
 bpl -
 ldx !on
 rep #$20
 txa
 clc
 adc.w #!FTN
 sta !on
 sep #$20
 ldy !oi
 ldx #$0000
- lda.l FireT|$800000,x
 clc
 adc !t0
 sta !OAM,y
 lda.l FireT+1|$800000,x
 clc
 adc !t0+1
 sta !OAM+1,y
 rep #$20
 lda.l FireT+2|$800000,x
 sta !OAM+2,y
 iny
 iny
 iny
 iny
 inx
 inx
 inx
 inx
 sep #$20
 cpx.w #!FTN*4
 bne -
 sty !oi
 ; ---- embers: torn off where the flames touch the ball, carried by the same stream as the smoke
 rep #$30
 ldx #$0000
.em lda !FEMB+8,x
 bne +
 jmp .en
+ dec
 sta !FEMB+8,x
 lda !FEMB+2,x         ; the cell of the stream it is in
 xba
 and #$00f8
 asl
 sta !t0
 lsr
 lsr
 lsr
 clc
 adc !t0
 asl
 sta !t0
 lda !FEMB,x
 xba
 and #$00f8
 lsr
 lsr
 clc
 adc !t0
 clc
 adc #38
 tay
 lda !psi+36,y
 sec
 sbc !psi-36,y
 %asr16()
 %asr16()
 clc
 adc !FEMB,x
 clc
 adc !FEMB+4,x
 sta !FEMB,x
 lda !psi-2,y
 sec
 sbc !psi+2,y
 %asr16()
 %asr16()
 clc
 adc !FEMB+2,x
 clc
 adc !FEMB+6,x
 sta !FEMB+2,x
 lda !FEMB+4,x         ; its own speed fades, then it only drifts and rises
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 eor #$ffff
 sec
 adc !FEMB+4,x
 sta !FEMB+4,x
 lda !FEMB,x           ; to the screen: 2.37 screen dots per dot of the picture
 sec
 sbc #$0c00
 cmp #$6800
 bcs .ek
 sta !t0
 lsr
 lsr
 sta !t0+2
 lsr
 clc
 adc !t0+2
 clc
 adc !t0
 clc
 adc !t0
 xba
 and #$00ff
 pha
 lda !FEMB+2,x
 clc
 adc #$0800
 cmp #$5c00
 bcs .ep
 sta !t0
 lsr
 lsr
 sta !t0+2
 lsr
 clc
 adc !t0+2
 clc
 adc !t0
 clc
 adc !t0
 and #$ff00
 sta !t0
 pla
 ora !t0
 ldy !oi
 sta !OAM,y
 lda !FEMB+8,x         ; bright, orange, red
 cmp #26
 bcs +
 cmp #12
 lda #$207e
 bcs ++
 inc
 bra ++
+ lda #$207d
++ sta !OAM+2,y
 iny
 iny
 iny
 iny
 sty !oi
 ldy !on
 sep #$20
 lda #$00
 sta !OHI,y
 rep #$20
 iny
 sty !on
 bra .en
.ep pla
.ek stz !FEMB+8,x
.en txa
 clc
 adc #10
 tax
 cmp.w #!FND*10
 bcs +
 jmp .em
+ sep #$20
 rts
TkFire:
 jml FireTask|$800000
