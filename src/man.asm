; ================================================================= 6. a man. 13 weights, 12 sticks, 11 joints with muscles: his body is simulated 120 times a second in the interrupt (man_step.asm),
; a learned controller feels 19 things and moves 8 joints 30 times a second (man_mind.asm). nothing holds him up. the background draws him (man2.asm); floor, shadow and balls move 60 times a second.
!yaw = $60           ; camera, 8.8
!mt = $62            ; frames since the start
!mrow = $64          ; row of the controller's table
!rrdy = $66
!rup = $67
!rc = $68
!pg = $6a            ; the page with his newest places
!cam = $6c           ; what the camera follows, 1/256 dot
!shw = $6e           ; which shadow belongs to the picture shown: 0 or $80
!hy1 = $70           ; height of his hip in that picture
!oz = $72            ; floor under the camera, fraction of the dot spacing
!yp = $74            ; camera swing
!mdx = $76
!mdy = $78
!yv = $7a
!yvs = $7c
!rbx = $7e
!rbz = $80
!hy2 = $82
!bn = $84
!snd = $86
; the background's own
!Q = $0b00           ; the still
!JX = $0b40
!JY = $0b80
!JX2 = $0bc0
!JY2 = $0c00
!ZS = $0c40
!ZC = $0c60
!sxs = $0c80
!sys = $0cc0
!dps = $0d00
!uxs = $0d40
!uys = $0d80
!ord = $0dc0
!key = $0e00
!UX = $0e80          ; shadows, two of each: 20 x, 20 y, and the hip's height
!RP = 15
!RJ = 20
!x0 = $a8
!y0 = $aa
!x1 = $ac
!y1 = $ae
!r0 = $b0
!r1 = $b2
!d0 = $b4
!d1 = $b6
!n = $b8
!sl = $ba
!dw = $bc
!wd = $be
!cx2 = $c0
!ra = $c2
!bas = $c4
!jv = $c6
!cn = $c8
!tt = $ca
!prt = $cc
!buf = $d0
!m0 = $d2
!m1 = $d4
!ms_ = $d6
!cc = $d8
!ss = $da
!ww = $dc
!w0 = $e0
!w1 = $e2
!lp = $e4
!px = $e8
!pz = $ea
!mtl = $ec
!fra = $ee          ; left edge: fraction, and what a row adds to it
!dfr = $f0
!adr = $f2
!dad = $f4
!cad = $f6
!dir = $f8
!seg = $fa
!top = $fc
!utp = $88          ; first row of the picture to upload, * 128
!air2 = $8c         ; how far his lowest point was off the ground, in the picture being drawn, in the one shown
!air1 = $8e
!go = $90
!stp = $8a          ; and of the one on screen
!tops = $0e40
!OX = $0e50
!OY = $0e60
!RUNX = 128
!RUNY = 178

InMan:
 lda !t4
 bne .s1
 ldx #$0000
 stx !dst
 ldx #ManM
 lda.b #ManM>>16
 ldy #$4000
 jsr VramLo
 %vram(ManObj,4096,$4000)
 %vram(StatObj,2048,$5400)
 rts
.s1 cmp #$01
 bne .s2
 ldx #$0000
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
+ %palette(ManPal)
 lda #$07
 sta $2105
 lda #$02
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
 %hdma(6,3,$21,ManG)
 lda #$c0
 sta !hdm
 lda #$ff
 sta !lbox
 lda #188
 sta !capy
 rep #$20
 ldx #$003e
- stz !yaw,x
 dex
 dex
 bpl -
 ldx #$06fe
- stz $0800,x
 dex
 dex
 bpl -
 ; ---- his places now ($0800) and one step ago ($0900), his angles, how fast they turn
 ldx #$0032
- lda.l ManQ|$800000,x
 sta $0800,x
 lda.l ManO|$800000,x
 sta $0900,x
 dex
 dex
 bpl -
 ldx #$0016
- lda.l ManTh|$800000,x
 sta $087c,x
 dex
 dex
 bpl -
 ldx #$0016
- lda.l ManOm|$800000,x
 sta $084c,x
 dex
 dex
 bpl -
 ; ---- the two pages know each other, and round to different sides
 lda #$0100
 sta $08aa
 lda #$ff00
 sta $09aa
 lda #$0000           ; $0800 is written by the second step: halves down
 sta $08ac
 lda #$0001
 sta $08ae
 sta $09ac
 lda #$0002
 sta $09ae
 lda #$0003
 sta $08b0
 lda #$0004
 sta $09b0
 lda #$0800
 sta !pg
 lda #$f800           ; the camera starts a little behind
 sta !cam
 lda #$f7ce
 sta !yp
 lda !st
 beq +
 lda #$3000
 sta !yp
+
 lda $0802
 sta !hy1
 ldx #$001c           ; painting order to begin with
- txa
 sta !ord,x
 dex
 dex
 bpl -
 lda #199
 sta !irql
 lda #ManTask
 sta !bgp
 lda #ManUp
 sta !uph
 %a8()
 rts
.zero db 0
.tab db 28,$80,127,0,43,0,1,$80,0

ManUp:
 lda !go
 beq .no
 stz !go
 lda #$8c
 sta $2115
 ldx #$1900
 stx $4300
 lda #$7f
 sta $4304
 rep #$20
 lda !stp             ; from the top of the old or the new picture, whichever is higher
 cmp !utp
 bcc +
 lda !utp
+ sta $2116
 sta $4302
 eor #$ffff
 sec
 adc #12800
 sta $4305
 lda !utp
 sta !stp
 sep #$20
 lda !rup
 clc
 adc $4303
 sta $4303
 lda #$01
 sta $420b
 stz !rrdy
 rep #$20
 inc !rc
 %a8()
.no
 stz $211b
 stz $211b
 lda #151
 sta $211c
 stz $211c
 sta $211d
 stz $211d
 stz $211e
 stz $211e
 rts

UpMan:
 rep #$20
 lda !rc
 bne .go
 sep #$20
 stz !bri
 rep #$20
 jmp .cam
.go
 lda !mt
 cmp #288
 bcc +
 jmp .cam
+ inc !mt
 lsr
 bcs .step
 ; ---- a new thirtieth of a second: does somebody throw something? what does he feel, what does he do?
 asl
 sta !t0
 jsr ManThrow
 ldx !pg
 lda $00e8,x
 bne .limp
 txa
 tcd
 ldx.w !mrow
 jsl ManMindL|$800000
 lda #$0000
 tcd
.limp lda !mrow
 clc
 adc #212
 sta !mrow
.step ; ---- two steps of the body
 lda !pg
 eor #$0100
 phb
 pea $fbfb
 plb
 plb
 tcd
 jsl ManStepL|$800000
 tdc
 eor #$0100
 tcd
 jsl ManStepL|$800000
 tdc
 tax
 lda #$0000
 tcd
 plb
 stx !pg
 ; ---- a ball that is far away is gone
 ldy #$0000
.far lda $08cc,y
 beq .fn
 tya
 asl
 clc
 adc !pg
 tax
 lda $00c0,x
 ldx !pg
 sec
 sbc $0000,x
 clc
 adc #31500
 cmp #63001
 bcc .fn
 lda #$0000
 sta $08cc,y
 sta $09cc,y
.fn iny
 iny
 cpy #2*!NBALL
 bne .far
 ldx !pg
 ; ---- once he is down he lets go
 lda $0006,x
 sec
 sbc #20*256
 bmi .down
 lda $0002,x
 sec
 sbc #12*256
 bpl .up
.down lda #$0001
 sta $08e8
 sta $09e8
.up ; ---- the first touch of each ball is heard
 lda $0af0
 ora $0af4
 ora $0af8
 beq .cam
 lda $0af0
 asl
 ora $0af4
 asl
 ora $0af8
 stz $0af0
 stz $0af4
 stz $0af8
 sta !t0
 lda !snd
 eor #$ffff
 and !t0
 beq .cam
 ora !snd
 sta !snd
 %a8()
 ldx #$3004|(4<<3)    ; thump
 lda #$01
 jsr Spc
 rep #$20
.cam ;m16
 ; ---- a new picture is finished: it goes up in the next vblank, together with the sprites and the scroll values worked out now
 lda !rrdy
 and #$00ff
 beq .same
 lda !mt              ; but not a big one in a frame that also has to think while balls are about
 lsr
 bcs .yes
 lda !utp
 cmp #4600
 bcs .yes
 lda $08cc
 ora $08ce
 ora $08d0
 bne .same
.yes lda #$0001
 sta !go
 ldx #$0000
 lda !rup
 and #$00ff
 beq +
 ldx #$0080
+ stx !shw
 lda !UX+$78,x
 sta !hy1
 lda !UX+$7a,x
 sta !air1
.same
 ; ---- the camera swings from side to side and follows his hip
 lda !yp
 clc
 adc #210
 sta !yp
 xba
 and #$00ff
 sec
 sbc #$0040
 and #$00ff
 asl
 tax
 lda CamC,x
 asl
 sta !t0
 asl
 asl
 asl
 asl
 asl
 sec
 sbc !t0
 sta !yaw
 ldx !pg
 lda $0000,x
 clc
 adc #$0a00
 sec
 sbc !cam
 cmp #$8000
 ror
 cmp #$8000
 ror
 cmp #$8000
 ror
 clc
 adc !cam
 sta !cam
 asl
 asl
 asl
 sta !oz
 lda !yaw+1
 and #$00ff
 asl
 sta !yv
 clc
 adc #$0180           ; sin(a) = cos(a - 64)
 and #$01ff
 sta !yvs
 ; ---- where the picture goes: his hip now, not when he was drawn
 ldx !pg
 lda $0000,x
 sec
 sbc !cam
 sta !mx
 jsr ManX
 sta !mdx
 ldx !pg
 lda $0002,x
 sec
 sbc !hy1
 bpl +                ; an old picture never sinks into the ground
 clc
 adc !air1
 bmi ++
 lda $0002,x
 sec
 sbc !hy1
 bra +
++ lda !air1
 eor #$ffff
 inc
+ sta !mx
 lda #$0059
 sta !my
 jsr Smul
 asl
 asl
 clc
 adc #$0080
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !mdy
 jsr ManBalls
 jsr ManShade
 jsr ManDots
 lda #320+93
 sta !M7+4
 sec
 sbc #!RUNX
 sec
 sbc !mdx
 sta !M7
 lda #320+64
 sta !M7+6
 sec
 sbc #!RUNY
 clc
 adc !mdy
 sta !M7+2
 %a8()
 rts

; mx = along his path from the camera, 1/256 dot -> A = across the screen, t3 = towards us, both in pixels
ManX: ;m16
 lda !mx
 sta !t4
 ldx !yv
 lda CamP,x
 sta !my
 jsr Smul
 clc
 adc #$8020
 lsr
 lsr
 lsr
 lsr
 lsr
 lsr
 sec
 sbc #$0200
 pha
 lda !t4
 sta !mx
 ldx !yvs
 lda CamP,x
 sta !my
 jsr Smul
 eor #$ffff
 inc
 xba                  ; a quarter: we look a little from above. * 4 / 4
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !t3
 pla
 rts

; t0 = 2 * step: is it time for a ball?
ManThrow: ;m16
 ldy #$0000
 ldx #$0000
.b lda.l ManTWhen|$800000,x
 cmp !t0
 bne .n
 phx
 ldx !pg
 lda $0004,x          ; from his neck
 plx
 clc
 adc.l ManTDx|$800000,x
 sta !t1
 lda.l ManTY|$800000,x
 sta !t2
 phx
 phy
 lda.l ManTVx|$800000,x
 sta !t3
 lda.l ManTVy|$800000,x
 sta !t4
 lda.l ManTKind|$800000,x
 sta $08cc,x
 sta $09cc,x
 tya
 clc
 adc !pg
 tax
 lda !t1
 sta $00c0,x
 lda !t2
 sta $00c2,x
 txa
 eor #$0100
 tax
 lda !t1
 sec
 sbc !t3
 sta $00c0,x
 lda !t2
 sec
 sbc !t4
 sta $00c2,x
 ply
 plx
.n iny
 iny
 iny
 iny
 inx
 inx
 cpx #2*!NBALL
 bne .b
 rts

; the balls, 60 times a second: 2 x 2 or 3 x 3 sprites, in front of him or behind
ManBalls: ;m16
 stz !bn
.b ldx !bn
 lda $08cc,x
 beq .n
 sta !t6
 txa
 asl
 clc
 adc !pg
 tax
 lda $00c2,x
 sta !t5              ; height
 lda $00c0,x
 sec
 sbc !cam
 sta !mx
 jsr ManX
 clc
 adc #!RUNX
 sta !rbx
 lda !t3
 clc
 adc #!RUNY
 sta !rbz             ; its place on the floor
 lda !t5
 sta !mx
 lda #$0059
 sta !my
 jsr Smul
 asl
 asl
 xba
 and #$00ff
 sta !t5              ; height in pixels
 %a8()
 lda #$04             ; nearer than he: in front
 ldx !t3
 bmi +
 lda #$34
+ sta !sat
 rep #$20
 lda !t6
 cmp #$0006
 beq .big
 lda !rbx
 sec
 sbc #16
 sta !t0
 lda !rbz
 sec
 sbc !t5
 sec
 sbc #16
 sta !t1
 ldx #$0000
 ldy #$0202
 jsr ManTiles
 ldx #$0005
 bra .sh
.big lda !sat
 clc
 adc #$0002
 sta !sat
 lda !rbx
 sec
 sbc #24
 sta !t0
 lda !rbz
 sec
 sbc !t5
 sec
 sbc #24
 sta !t1
 ldx #$0004
 ldy #$0303
 jsr ManTiles
 ldx #$000b
.sh ; ---- its shadow: a few blobs side by side
 stx !t6
 lda !t5
 lsr
 sta !t0
 lsr
 lsr
 clc
 adc !t0
 clc
 adc !rbx
 sec
 sbc #8
 sta !t0
 lda !t5
 lsr
 lsr
 eor #$ffff
 sec
 adc !rbz
 sec
 sbc #4
 sta !t1
 jsr ManBlob
 lda !t0
 pha
 sec
 sbc !t6
 sta !t0
 jsr ManBlob
 pla
 clc
 adc !t6
 sta !t0
 jsr ManBlob
.n lda !bn
 inc
 inc
 sta !bn
 cmp #2*!NBALL
 beq +
 jmp .b
+ rts

; X = first tile, Y = columns, rows (same number). t0, t1 = corner, sat = attributes
ManTiles: ;m16
 stx !t2
 tya
 and #$00ff
 sta !t3
 sta !t4
.r lda !t0
 sta !sx
 lda !t3
 sta !mx
 lda !t2
 sta !my
.c lda !t1
 cmp #$0010
 bcc .k
 cmp #$00c8
 bcs .k
 %a8()
 sta !sy
 lda #$02
 sta !ssz
 lda !my
 sta !stl
 jsr Spr
 rep #$20
.k ;m16
 lda !sx
 clc
 adc #16
 sta !sx
 inc !my
 inc !my
 dec !mx
 bne .c
 lda !t1
 clc
 adc #16
 sta !t1
 lda !t2
 clc
 adc #$0020
 sta !t2
 dec !t4
 bne .r
 rts

; one dark blob on the floor at t0, t1, behind him: two small sprites
ManBlob: ;m16
 lda !t1
 cmp #117             ; the floor begins here
 bcc .x
 cmp #190
 bcs .x
 xba
 sta !t2
 lda !t0
 cmp #248
 bcs .x
 ldx !oi
 ora !t2
 sta !OAM,x
 adc #$0008
 sta !OAM+4,x
 lda #$020a
 sta !OAM+2,x
 inc
 sta !OAM+6,x
 txa
 adc #$0008
 tax
 jmp ManSmall
.x rts

; X = where the list ends now: everything added since !oi was small and on screen
ManSmall: ;m16
 txa
 sec
 sbc !oi
 lsr
 lsr
 stx !oi
 tay
 beq .x
 ldx !on
.l stz !OHI,x
 inx
 inx
 dey
 dey
 beq .e
 bpl .l
 dex
.e stx !on
.x rts

; his shadow: a blob for eleven of his joints, two small sprites each
ManShade: ;m16
 lda !rc
 ora !go
 bne +
 rts
+ lda !mdx
 clc
 adc #!RUNX-8
 sta !t2
 ldx !oi
 ldy !shw
 tya
 clc
 adc #30
 sta !t6
.j lda !UX+$28,y
 clc
 adc #!RUNY-4
 cmp #117
 bcc .n
 cmp #190
 bcs .n
 xba
 sta !t1
 lda !UX,y
 clc
 adc !t2
 cmp #248
 bcs .n
 ora !t1
 sta !OAM,x
 adc #$0008
 sta !OAM+4,x
 lda #$020a
 sta !OAM+2,x
 inc
 sta !OAM+6,x
 txa
 adc #$0008
 tax
.n iny
 iny
 cpy !t6
 bne .j
 jmp ManSmall

; 49 dots on the floor. u = (cos, sin * tilt) * spacing across his path, v along it. first dot = middle - 3u - (3 + phase) v
ManDots: ;m16
 ldx !yv
 lda CamGX,x
 sta !t3              ; vx
 lda CamGY,x
 sta !t4              ; uy
 ldx !yvs
 lda CamGX,x
 sta !t2              ; ux
 lda CamGY,x
 eor #$ffff
 inc
 sta !t5              ; vy
 lda !oz
 xba
 and #$00ff
 lsr
 sta !my
 lda !t3
 sta !mx
 jsr Smul
 asl
 sta !t0
 lda !oz
 xba
 and #$00ff
 lsr
 sta !my
 lda !t5
 sta !mx
 jsr Smul
 asl
 sta !t1              ; phase * v
 lda #(!RUNX-4)*64
 sec
 sbc !t0
 sbc !t2
 sbc !t2
 sbc !t2
 sbc !t3
 sbc !t3
 sbc !t3
 sta !rbx
 lda #(!RUNY-4)*256
 sec
 sbc !t1
 sbc !t4
 sbc !t4
 sbc !t4
 sbc !t5
 sbc !t5
 sbc !t5
 sta !rbz
 ; ---- where the seven dots of a row are, seen from its first
 stz !OX
 stz !OY
 ldx #$0000
- lda !OX,x
 clc
 adc !t2
 sta !OX+2,x
 lda !OY,x
 clc
 adc !t4
 sta !OY+2,x
 inx
 inx
 cpx #$000c
 bne -
 lda #$0007
 sta !t6
 ldx !oi
.row lda !rbz          ; a row that is nowhere on the floor?
 cmp #126*256
 bcc .low
 cmp #181*256
 bcc .in
 lda !OY+12           ; below: does it come up?
 bpl .no
 bra .in
.low lda !OY+12
 bmi .no
.in
 lda !rbz             ; only on the floor
 clc
 adc !OY+0
 cmp #126*256
 bcc .s0
 cmp #181*256
 bcs .s0
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+0
 cmp #252*64
 bcs .s0
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s0
 lda !rbz             ; only on the floor
 clc
 adc !OY+2
 cmp #126*256
 bcc .s2
 cmp #181*256
 bcs .s2
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+2
 cmp #252*64
 bcs .s2
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s2
 lda !rbz             ; only on the floor
 clc
 adc !OY+4
 cmp #126*256
 bcc .s4
 cmp #181*256
 bcs .s4
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+4
 cmp #252*64
 bcs .s4
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s4
 lda !rbz             ; only on the floor
 clc
 adc !OY+6
 cmp #126*256
 bcc .s6
 cmp #181*256
 bcs .s6
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+6
 cmp #252*64
 bcs .s6
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s6
 lda !rbz             ; only on the floor
 clc
 adc !OY+8
 cmp #126*256
 bcc .s8
 cmp #181*256
 bcs .s8
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+8
 cmp #252*64
 bcs .s8
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s8
 lda !rbz             ; only on the floor
 clc
 adc !OY+10
 cmp #126*256
 bcc .s10
 cmp #181*256
 bcs .s10
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+10
 cmp #252*64
 bcs .s10
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s10
 lda !rbz             ; only on the floor
 clc
 adc !OY+12
 cmp #126*256
 bcc .s12
 cmp #181*256
 bcs .s12
 and #$ff00
 sta !t1
 lda !rbx             ; and on the screen. sixty-fourths of a pixel
 clc
 adc !OX+12
 cmp #252*64
 bcs .s12
 asl
 asl
 xba
 and #$00ff
 ora !t1
 sta !OAM,x
 lda #$020c
 sta !OAM+2,x
 inx
 inx
 inx
 inx
.s12
.no lda !rbx
 clc
 adc !t3
 sta !rbx
 lda !rbz
 clc
 adc !t5
 sta !rbz
 dec !t6
 beq +
 jmp .row
+ jmp ManSmall

ManTask:
 jml ManMain|$800000
