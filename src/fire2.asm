FireTask:
 rep #$30
 ldx #$01fe
- stz !psi,x
 stz !omg,x
 dex
 dex
 bpl -
 lda #$3a5d
 sta !frn
 lda #$3000
 sta !fnew
 lda #$9000
 sta !fold
 ldx #$001e           ; the whirls start in pairs above the flames
- txa
 lsr
 and #$0001
 beq +
 lda #$2000
+ clc
 adc #$3000
 sta !fvx,x
 txa
 asl
 xba
 clc
 adc #$1800
 sta !fvy,x
 stz !fvg,x
 dex
 dex
 bpl -
 sep #$20             ; both pictures and their surroundings empty
 stz $2181
 lda #$10
 sta $2182
 lda #$01
 sta $2183
 ldx #$8008
 stx $4310
 ldx #InCv_zero
 stx $4312
 stz $4314
 ldy #110
- ldx #512
 stx $4315
 lda #$02
 sta $420b
 dey
 bne -
 rep #$20
 ldx #$00be
- lda.l FireS|$800000,x
 sta !fsr,x
 dex
 dex
 bpl -
 lda #$0001           ; every block may hold something at first
 ldx #$03fe
- sta $1000,x
 dex
 dex
 bpl -
 ldx #$01fe            ; the ball starts cold, no embers
- stz $0e00,x
 dex
 dex
 bpl -
 stz !fnow
 stz !fph
 lda !fbx8
 sta !flx
 lda !fby8
 sta !fly
 phb
 pea $7f7f
 plb
 plb
 lda #80
 sta !fnx
 lda #52
 sta !fcy
 lda #$9000+8*128+40
 sta !fk
.pre ldy !fk
 jsr .row
 lda !fk
 clc
 adc #$0080
 sta !fk
 lda !fnx
 and #$0003
 beq +
 dec !fcy
 bpl +
 stz !fcy
+ dec !fnx
 bne .pre
 plb
.f lda #$0003
 jsl CvPaceL|$800000
 ; ---- spin onto the grid, shared between four cells
 ldx #$01fe
- lda !omg,x
 %asr16()
 sta !omg,x
 dex
 dex
 bpl -
 ldx #$001e
.dep stx !fix
 lda !fvy,x
 clc
 adc #$0400
 xba
 and #$00f8
 asl
 sta !fk              ; cell row * 16
 lsr
 lsr
 lsr
 clc
 adc !fk              ; * 18
 asl
 sta !fk
 lda !fvx,x
 clc
 adc #$0400
 xba
 and #$00f8
 lsr
 lsr
 clc
 adc !fk
 tay
 cpy #$01d0
 bcs .nd
 lda !fvg,x
 %asr16()
 pha
 clc
 adc !omg,y
 sta !omg,y
 pla
 %asr16()
 %asr16()
 pha
 clc
 adc !omg+2,y
 sta !omg+2,y
 lda $01,s
 clc
 adc !omg-2,y
 sta !omg-2,y
 lda $01,s
 clc
 adc !omg+36,y
 sta !omg+36,y
 pla
 clc
 adc !omg-36,y
 sta !omg-36,y
.nd ldx !fix
 dex
 dex
 bpl .dep
 ; ---- hot gas in the middle wants up: that is spin too, one way on its left and the other way on its right
 ldx #38
 lda #$000b
 sta !fcy
.s1 ldy #$0000
- lda !omg,x
 clc
 adc !fsr,y
 sta !omg,x
 inx
 inx
 iny
 iny
 cpy #$0020
 bne -
 inx
 inx
 inx
 inx
 dec !fcy
 bne .s1
 ; ---- stream: four rounds of relaxation, starting from the last answer. the ball is one closed line of the stream
 lda !fby
 lsr
 lsr
 lsr
 inc
 sta !fk
 asl
 asl
 asl
 clc
 adc !fk
 asl
 sta !fk
 lda !fbx
 lsr
 lsr
 lsr
 inc
 clc
 adc !fk
 asl
 sta !fbc
 lda !fbx8            ; how far the ball went since the last picture
 tax
 sec
 sbc !flx
 stx !flx
 %asr16()
 sta !fhu
 lda !fby8
 tax
 sec
 sbc !fly
 stx !fly
 %asr16()
 sta !fhv
 lda #$0004
 sta !fk
.rel ldx #38
 ldy #$000b
.r1
!k = 0
while !k < 32
 lda !psi-2+!k,x
 clc
 adc !psi+2+!k,x
 clc
 adc !psi-36+!k,x
 clc
 adc !psi+36+!k,x
 clc
 adc !omg+!k,x
 %asr16()
 %asr16()
 sta !psi+!k,x
!k #= !k+2
endwhile
 txa
 clc
 adc #$0024
 tax
 dey
 beq +
 jmp .r1
+
 ldx #$0022           ; open below and above
- lda !psi+36,x
 sta !psi,x
 lda !psi+396,x
 sta !psi+432,x
 dex
 dex
 bpl -
 ldx !fbc
 lda !psi-2,x
 clc
 adc !psi+2,x
 %asr16()
 sta !fpx
 lda !fpx
 sec
 sbc !fhu
 clc
 adc !fhv
 clc
 adc !psi-38,x
 %asr16()
 sta !psi-38,x
 lda !fpx
 sec
 sbc !fhu
 clc
 adc !psi-36,x
 %asr16()
 sta !psi-36,x
 lda !fpx
 sec
 sbc !fhu
 sec
 sbc !fhv
 clc
 adc !psi-34,x
 %asr16()
 sta !psi-34,x
 lda !fpx
 clc
 adc !fhv
 clc
 adc !psi-2,x
 %asr16()
 sta !psi-2,x
 lda !fpx
 clc
 adc !psi+0,x
 %asr16()
 sta !psi+0,x
 lda !fpx
 sec
 sbc !fhv
 clc
 adc !psi+2,x
 %asr16()
 sta !psi+2,x
 lda !fpx
 clc
 adc !fhu
 clc
 adc !fhv
 clc
 adc !psi+34,x
 %asr16()
 sta !psi+34,x
 lda !fpx
 clc
 adc !fhu
 clc
 adc !psi+36,x
 %asr16()
 sta !psi+36,x
 lda !fpx
 clc
 adc !fhu
 sec
 sbc !fhv
 clc
 adc !psi+38,x
 %asr16()
 sta !psi+38,x
 dec !fk
 bne .rel
 ; ---- the whirls ride the stream, and rise
 ldx #$001e
.mv stx !fix
 lda !fvy,x
 xba
 and #$00f8
 asl
 sta !fk
 lsr
 lsr
 lsr
 clc
 adc !fk
 asl
 sta !fk
 lda !fvx,x
 xba
 and #$00f8
 lsr
 lsr
 clc
 adc !fk
 clc
 adc #38
 tay
 lda !psi+36,y
 sec
 sbc !psi-36,y
 clc
 adc !fvx,x
 cmp #$0400
 bcs +
 lda #$0400
+ cmp #$7c00
 bcc +
 lda #$7c00
+ sta !fvx,x
 lda !psi-2,y
 sec
 sbc !psi+2,y
 clc
 adc !fvy,x
 sec
 sbc #$0180
 sta !fvy,x
 bmi .new
 cmp #$5400
 bcs .new
 lda !fvg,x           ; slowly spent
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 %asr16()
 eor #$ffff
 sec
 adc !fvg,x
 sta !fvg,x
 bra .nm
.new txa
 and #$0006
 cmp #$0006
 bne .edge
 lda !fby8
 sec
 sbc #$0200
 sta !fvy,x
 txa
 and #$0008
 beq .bl
 lda !fbx8
 clc
 adc #$0b00
 sta !fvx,x
 lda.w #-!FSHED
 sta !fvg,x
 bra .nm
.bl lda !fbx8
 sec
 sbc #$0b00
 sta !fvx,x
 lda.w #!FSHED
 sta !fvg,x
 bra .nm
.edge jsr Rnd          ; reborn at the edge of the fire: left ones turn one way, right ones the other
 and #$07ff
 sta !fk
 txa
 and #$0002
 beq .lf
 lda #$4a00
 clc
 adc !fk
 sta !fvx,x
 jsr Rnd
 and #$03ff
 clc
 adc #$0180
 bra .sg
.lf lda #$3600
 sec
 sbc !fk
 sta !fvx,x
 jsr Rnd
 and #$03ff
 clc
 adc #$0180
 eor #$ffff
 inc
.sg sta !fvg,x
 jsr Rnd
 and #$0fff
 clc
 adc #$4000
 sta !fvy,x
.nm ldx !fix
 dex
 dex
 bmi +
 jmp .mv
+ ; ---- move the picture: every 8 x 8 block comes from where the stream was
 phb
 pea $7f7f
 plb
 plb
 lda #38
 sta !fk              ; grid
 stz !fcy
 lda !fnew            ; which blocks of this half of the memory hold anything
 bmi +
 lda #$1000
 bra ++
+ lda #$1200
++ sta !ffl
.by stz !fcx
.bx lda !frn           ; rounding is up to chance, so slow flow still moves and no seam stays
 lsr
 bcc +
 eor #$b400
+ sta !frn
 and #$00ff
 sta !fdi
 ldx !fk
 lda.l $000000+!psi-2,x
 sec
 sbc.l $000000+!psi+2,x
 sta !fpx
 lda #$0080
 sec
 sbc !fpx
 bpl +
 lda #$0000
+ clc
 adc !fdi
 xba
 and #$000f
 cmp #$0009
 bcc +
 lda #$0009
+ xba
 lsr
 sta !fnx             ; rows below, * 128
 lda.l $000000+!psi+36,x
 sec
 sbc.l $000000+!psi-36,x
 clc
 adc !fdi
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ eor #$ffff
 inc
 clc
 adc !fnx
 clc
 adc !fcy
 clc
 adc !fcx
 pha
 clc
 adc !fold
 tax
 lda !fcy
 clc
 adc !fcx
 clc
 adc !fnew
 tay
 pla
 lda.w 0*128+0,x       ; nothing there? then there is nothing to move
 ora.w 0*128+6,x
 ora.w 1*128+4,x
 ora.w 2*128+2,x
 ora.w 3*128+6,x
 ora.w 4*128+0,x
 ora.w 5*128+4,x
 ora.w 6*128+2,x
 ora.w 7*128+0,x
 ora.w 7*128+6,x
 bne .full
 ldx !ffl
 lda.l $7e0000,x
 beq .bn              ; and it was empty here before
 lda #$0000
 sta.l $7e0000,x
!r = 0
while !r < 8
!k = 0
while !k < 8
 sta.w !r*128+!k,y
!k #= !k+2
endwhile
!r #= !r+1
endwhile
.bn jmp .bd
.full
!r = 0
while !r < 8
!k = 0
while !k < 8
 lda.w !r*128+!k,x
 sta.w !r*128+!k,y
!k #= !k+2
endwhile
!r #= !r+1
endwhile
 ldx !ffl
 lda #$0001
 sta.l $7e0000,x
.bd inc !ffl
 inc !ffl
 inc !fk
 inc !fk
 lda !fcx
 clc
 adc #$0008
 sta !fcx
 cmp #128
 bcs +
 jmp .bx
+ inc !fk
 inc !fk
 inc !fk
 inc !fk
 lda !fcy
 clc
 adc #$0400
 sta !fcy
 cmp #$2c00
 bcs +
 jmp .by
+ ; ---- around the ball: gas that touches it cools, so it is older when it leaves; what is burnt out goes; only flames, not smoke, stay on our side of it
 lda !fnow
 sta !fpx
 xba
 ora !fpx
 sta !fpx
 lda !fby
 sec
 sbc #$000d
 xba
 lsr
 clc
 adc !fbx
 sec
 sbc #$000d
 and #$fffe
 clc
 adc !fnew
 tay
 ldx #$001a
.cl
!k = 0
while !k < 26
 lda.w !k,y
 beq .c!k
if !k > 4 && !k < 20
 bit #$00ff
 beq +
 bit #$ff00
 beq +
 sec
 sbc #!FCOOL*$0101
 sta.w !k,y
+
endif
 lda !fpx             ; its age, both dots
 sec
 sbc.w !k,y
 bit #$4040
 beq +
 lda #$0000
 sta.w !k,y
 bra .c!k
+ and #$007f
 cmp #24
 bcc .c!k
 lda.w !k,y
 and #$7f7f
 sta.w !k,y
.c!k
!k #= !k+2
endwhile
 tya
 clc
 adc #$0080
 tay
 dex
 beq +
 jmp .cl
+
 ; ---- new flame
 lda !fnew
 bmi +
 ldx #$1000
 bra ++
+ ldx #$1200
++ lda #$0001
!k = 0
while !k < 16
 sta.l $7e0000+(9*32)+8+!k,x
 sta.l $7e0000+(10*32)+8+!k,x
!k #= !k+2
endwhile
 lda !fph              ; one and two in turn
 lsr
 lsr
 and #$0001
 sec
 adc !fnow
 and #$007f
 sta !fnow
 lda !ffp
 clc
 adc #$0006
 sta !ffp
 lda !fph             ; hot in the middle, cooler to the sides, tongues that wander
 clc
 adc #$0004
 sta !fph
 stz !fcy
 lda !fnew
 clc
 adc #78*128+40
 pha
 tay
 jsr .row
 pla
 pha
 clc
 adc #$0080
 tay
 jsr .row
 ply
 jsr .down
 tya
 clc
 adc #$0050
 tay
 jsr .down
 ; ---- a few blocks a time: what is burnt out becomes nothing
 lda !fnow            ; 64 ages and more is burnt out. every block is looked at two or three times before 128, when it would look new again
 sta !fpx
 xba
 ora !fpx
 sta !fpx
 lda #$0010
 sta !fk
.er lda !fer
 clc
 adc #$0008
 bit #$0078
 bne .es
 clc
 adc #$0380
 cmp #$2c00
 bcc .es
 lda #$0000
.es sta !fer
 clc
 adc !fnew
 tay
 ldx #$0008
.e1
!k = 0
while !k < 8
 lda.w !k,y
 beq +
 lda !fpx
 sec
 sbc.w !k,y
 and #$4040
 beq +
 jsr .e!k
+
!k #= !k+2
endwhile
 tya
 clc
 adc #$0080
 tay
 dex
 bne .e1
 dec !fk
 bne .er
 plb
 ; ---- colours: age by age
 lda !fnow
 clc
 adc #127
 asl
 tax
 ldy #$0002
- lda.l FireR|$800000,x
 sta !PAL,y
 dex
 dex
 iny
 iny
 cpy #256
 bne -
 jsl FireLight|$800000
 lda !fnew
 sta !cbuf
 ldx !fold
 sta !fold
 stx !fnew
 jsl CvShowL|$800000
 lda !fnew
 sep #$20
 lda #$01
 sta !pdirty
 rep #$20
 jmp .f
!k = 0
while !k < 8
.e!k ;m16
 sep #$20
!i = 0
while !i < 2
 lda.w !k+!i,y
 beq +
 lda !fpx
 sec
 sbc.w !k+!i,y
 and #$40
 beq +
 lda #$00
 sta.w !k+!i,y
+
!i #= !i+1
endwhile
 rep #$20
 rts
!k #= !k+2
endwhile
.down ;m16
 ldx #$0018
- lda $0000,y
 sta $0100,y
 sta $0200,y
 sta $0300,y
 sta $0400,y
 iny
 iny
 dex
 bne -
 rts
.row ;m16              ; 24 pairs of dots at Y, all older by !fcy
 ldx #$0000
.rw txa
 asl
 clc
 adc !fph
 and #$007e
 phx
 tax
 lda.l $000000+!fnt,x
 plx
 clc
 adc.l $000000+!fpt,x
 clc
 adc !fcy
 sta !fpx
 lda !frn
 lsr
 bcc +
 eor #$b400
+ sta !frn
 and #$0003
 clc
 adc !fpx
 cmp #62
 bcc +
 lda #$0000
 bra .rs
+ eor #$ffff
 sec
 adc !fnow
 and #$007f
 bne +
 inc                  ; 0 means nothing there
+ sta !fpx
 xba
 ora !fpx
 sta !fpx
 txa
 clc
 adc !ffp
 and #$007e
 phx
 tax
 lda.l $000000+!fnt,x
 plx
 cmp #!FFRONT
 lda !fpx
 bcc .rs
 ora #$8080
.rs sta $0000,y
 iny
 iny
 inx
 inx
 cpx #$0030
 bne .rw
 rts
Rnd: ;m16
 lda !frn
 lsr
 bcc +
 eor #$b400
+ sta !frn
 rts
