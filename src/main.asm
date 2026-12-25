; IMPOSSIBLE - for a stock Super Nintendo. LoROM, FastROM, 4 MB, no add-on chip.
lorom
warnings disable Wfeature_deprecated
math pri on
check bankcross off
optimize address default
if not(defined("start"))
!start = 0
endif

macro a8()
 sep #$20
endmacro
macro a16()
 rep #$20
endmacro
macro asr()          ; 8-bit
 cmp.b #$80
 ror
endmacro
macro asr16()
 cmp.w #$8000
 ror
endmacro
macro smul(a,b)      ; 16-bit mode: A = (a * b) >> 8, b in -127..127
 lda <a>
 sta !mx
 lda <b>
 sta !my
 jsr Smul
endmacro

; ---- engine, direct page
!nmif = $00
!fr = $02
!st = $04
!sb = $06
!mb = $07
!adv = $0e
!scene = $10
!trans = $12         ; 0 playing, 1 fading out, 2 loading, 3 fading in
!lstep = $13
!bri = $14
!flash = $16
!seq = $18
!slot = $1a          ; place in the running order; !scene says which effect plays there
!oi = $1c
!on = $1e
!sx = $20
!sy = $22
!stl = $24
!sat = $25
!ssz = $26
!shake = $27
!txp = $28
!tx0 = $2a
!mf = $2c
!ms = $2d
!t0 = $30
!t1 = $32
!t2 = $34
!t3 = $36
!t4 = $38
!src = $3a
!len = $3d
!dst = $3f
!arpn = $41
!arpt = $42
!arpi = $43
!smode = $44
!hdm = $45
!cpu = $50
!fatt = $52
!mx = $54
!my = $56
!t5 = $58
!t6 = $5a
!cry = $5e
!bgp = $46            ; heavy scenes: entry of the renderer that runs in the background, across frames
!uph = $48            ; and a routine for its uploads
!lbox = $4a           ; wide screen: 160 lines, the rest of the frame is free for uploads
!capy = $4b
!ts = $4c
!capn = $4e
!irql = $5c
; $60-$ff: the running scene
!OAM = $0200
!OHI = $0420
!oio = $04a4
!pdirty = $04a6
!upe = $04c4
!PAL = $0500
!M7 = $07a0          ; hofs vofs x0 y0
!HP = $07b0          ; HDMA table pointers for channels 1-7, latched in vblank (0 = leave)
!PB = $0800          ; 4 KB: bit planes 0 and 1 of a 128 x 128 sprite page, in upload order
!SCR = $1800         ; 1 KB scratch
!WT = $1c00          ; window tables, two of everything
!pages = $07c0       ; sprite page halves to upload

incsrc ../build/balls_def.inc
incsrc ../build/slots.inc

org $008000
Reset:
 sei
 clc
 xce
 rep #$38
 lda #$0000
 tcd
 ldx #$1fff
 txs
 jml .fast|$800000
.fast
 %a8()
 lda #$80
 pha
 plb
 lda #$01
 sta $420d
 lda #$8f
 sta $2100
 stz $4200
 stz $420c
 ldx #$0000
- stz $2101,x
 stz $2101,x
 inx
 cpx #$0033
 bne -
 lda #$80
 sta $2115
 lda #$e0
 sta $2132
 ldx #$1bfe
 %a16()
- stz $0000,x
 dex
 dex
 bpl -
 %a8()
 ldx #$0200
 stx !oio
 lda #$ff
 sta !smode
 jsr SpcBoot
 jsr PreMode
 lda #$02
 sta !trans
 lda #!start
 sta !slot
 jsr Pick
 lda #$80
 sta $4200
Main:
 jsr WaitVB
 jsr Body
 ldx !bgp
 beq Main
 lda !trans
 cmp #$02
 beq Main
 ; ---- two jobs from now on: the renderer runs all the time, and once a frame an interrupt at the bottom of the picture runs everything else
 sei
 stz $4200
- lda $4212           ; raster effects may only be switched on in vblank
 bmi -
- lda $4212
 bpl -
 lda !hdm
 sta $420c
 ldx !irql
 stx $4209
 lda #$20
 sta $4200
 rep #$20
 lda #$1e7f
 tcs
 %a8()
 cli
 jmp (!bgp)

Tick:                ; the interrupt
 rep #$38
 pha
 phx
 phy
 phb
 phd
 lda #$0000
 tcd
 tsc
 sta !ts
 lda #$1fff
 tcs
 %a8()
 lda #$80
 pha
 plb
 lda $4211
 jsr Body
 lda !trans
 cmp #$02
 beq .kill
 rep #$20
 lda !ts
 tcs
 pld
 plb
 ply
 plx
 pla
 rti
.kill ;m8
 rep #$20
 lda #$1fff
 tcs
 %a8()
 stz !lbox
 ldx #$0000
 stx !bgp
 stx !uph
 lda $4210
 lda #$80
 sta $4200
 cli
 jmp Main

Body:
 jsr Upload
 %a16()
 inc !fr
 %a8()
 jsr Music
 ldx #$0000
 stx !oi
 stx !on
 jsr Trans
 jsr Timeline
 jsr Scroller
 lda !trans
 cmp #$02
 beq .skip
 rep #$20
 lda !scene
 and #$00ff
 asl
 tax
 %a8()
 jsr (SceneUpd,x)
.skip
 jsr OamEnd
 lda $2137
 lda $213d
 sta !cpu
 lda $213d
 and #$01
 sta !cpu+1
 lda $213f
 rts

SceneUpd: dw UpBall,UpBall,UpBall,UpStat,UpSea,UpHead,UpSilk,UpMan,UpCv,UpCv,UpCv,UpCv,UpCv,UpCv
SceneIni: dw InBall,InBall,InBall,InStat,InSea,InHead,InSilk,InMan,InCv,InCv,InCv,InCv,InCv,InCv
SceneMod: db 0,0,0,0,0,0,0,0,0,0,0,0,0,0

NMI:
 rep #$20
 pha
 %a8()
 lda.l $004210
 lda #$01
 sta.l $7e0000        ; !nmif, wherever the direct page happens to be
 rep #$20
 pla
 rti
IRQ: jml .f|$800000
.f jmp Tick

WaitVB:
 stz !nmif
- lda !nmif
 beq -
 rts

Upload:
 lda !trans
 cmp #$02
 bne +
 lda #$80
 sta $2100
+
 ldx !uph
 beq .nouph
 pea.w .nouph-1
 jmp (!uph)
.nouph ;m8
 ; ---- two bit planes of the sprite page: 64 columns at a time, every second character
 lda #$81
 sta $2115
 ldx #$1801
 stx $4300
 ldx #!PB
 stx $4302
 lda #$7e
 sta $4304
 lda !pages
 beq .nop
 jsr PlanesA
 lda !pages
 cmp #$02
 bcc .nop
 jsr PlanesB
.nop
 lda #$80
 sta $2115
 ldx #$0000
 stx $2102
 ldx #$0400
 stx $4300
 ldx #!OAM
 stx $4302
 ldx #$0220
 stx $4305
 lda #$01
 sta $420b
 ldx #$8000|200       ; sprite 100 comes first: the caption stays in front
 stx $2102
 lda !pdirty
 beq +
 stz !pdirty
 stz $2121
 ldx #$2200
 stx $4300
 ldx #!PAL
 stx $4302
 ldx #$0200
 stx $4305
 lda #$01
 sta $420b
+
 lda !M7
 sta $210d
 lda !M7+1
 sta $210d
 lda !M7+2
 sta $210e
 lda !M7+3
 sta $210e
 lda !M7+4
 sta $211f
 lda !M7+5
 sta $211f
 lda !M7+6
 sta $2120
 lda !M7+7
 sta $2120
 ldx !HP+4
 beq +
 stx $4332
+ ldx !HP+6
 beq +
 stx $4342
+
 lda !trans
 cmp #$02
 beq +
 lda !hdm
 sta $420c
 lda !bri
 ldx !lbox-1
 bmi .wide
 sta $2100
 bra ++
.wide sta $1f0b
 sta $1f0d
 bra ++
+ stz $420c
++ lda $2137
 lda $213d
 sta !upe
 lda $213d
 and #$01
 sta !upe+1
 lda $213f
 rts

macro planes(base)
 ldx #128
 ldy #$0000
 lda #$01
!q = 0
while !q < 16
 rep #$20
 lda #<base>+(!q&7)+((!q&8)*2)
 sta $2116
 stx $4305
 sep #$20
 lda #$01
 sta $420b
!q #= !q+1
endwhile
endmacro
PlanesA:
 %planes($6000)
 rts
PlanesB:
 %planes($6800)
 rts

; ================================================================= sound chip
SpcBoot:
 %a16()
 lda #$bbaa
- cmp $2140
 bne -
 %a8()
 lda #$cc
 sta !seq
 ldx #$0200
 stx !dst
 ldx #SpcCode
 stx !src
 ldx #SpcCodeE-SpcCode
 jsr .block
 ldx #$1800
 stx !dst
 ldx #SmpDir
 stx !src
 ldx #SmpDirE-SmpDir
 jsr .block
 ldx #$1900
 stx !dst
 ldx #Smp
 stx !src
 ldx #SmpE-Smp
 jsr .block
 ldx #$0200
 stx $2142
 stz $2141
 lda !seq
 sta $2140
- cmp $2140
 bne -
- lda $2141
 cmp #$a5
 bne -
 rts
.block
 stx !len
 lda.b #SpcCode>>16
 sta !src+2
 ldx !dst
 stx $2142
 lda #$01
 sta $2141
 lda !seq
 sta $2140
- cmp $2140
 bne -
 ldy #$0000
.b lda [!src],y
 sta $2141
 tya
 sta $2140
- cmp $2140
 bne -
 iny
 cpy !len
 bne .b
 tya
 clc
 adc #$02
 bne +
 inc
+ sta !seq
 rts

; A = command, X = b<<8 | a
Spc:
 stx $2142
 sta $2141
 lda !seq
 inc
 and #$7f
 bne +
 inc
+ sta !seq
 sta $2140
- cmp $2140
 bne -
 rts

macro sfx(voice,ins,note)
 ldx #(<note>)<<8|<voice>|(<ins><<3)
 lda #$01
 jsr Spc
endmacro


Pick:
 rep #$20
 lda !slot
 and #$00ff
 tax
 %a8()
 lda SlotSc,x
 sta !scene
 rts
PreMode:
 rep #$20
 lda !scene
 and #$00ff
 tax
 %a8()
 lda SceneMod,x
 cmp !smode
 beq +
 sta !smode
 rep #$20
 and #$00ff
 tax
 %a8()
 lda #$03
 jmp Spc
+ rts

; ================================================================= tracker: 6 bytes a row, 6 frames a row
Music:
 %a16()
 lda !ms
 asl
 sta !t0
 asl
 adc !t0
 tax
 %a8()
 inc !mb
 lda !mb
 cmp #96
 bcc +
 stz !mb
+ lda !mf
 beq .rhythm
 cmp #$01
 beq .melody
 cmp #$02
 beq .harmony
 bra .arp
.rhythm
 lda.l Songs+4,x
 beq +
 xba
 lda #3|(3<<3)
 jsr .on
+ lda.l Songs+5,x
 beq .arp
 rep #$20
 and #$00ff
 asl
 tay
 lda .drum-2,y
 tax
 %a8()
 lda #$01
 jsr Spc
 bra .arp
.melody
 lda.l Songs+0,x
 beq .arp
 xba
 phx
 rep #$20
 pha
 lda !scene
 and #$00ff
 tax
 %a8()
 lda #18
 asl
 asl
 asl
 sta !t2
 rep #$20
 pla
 plx
 %a8()
 lda !t2
 jsr .on
 bra .arp
.harmony
 lda.l Songs+2,x
 sta !arpt
 lda.l Songs+3,x
 beq +
 xba
 lda #2|(2<<3)
 jsr .on
+ lda.l Songs+1,x
 beq .arp
 sta !arpn
 stz !arpi
 xba
 lda #1|(17<<3)
 jsr .on
 bra .step
.arp                 ; the chip-tune trick: one voice, a new chord note every other frame
 lda !fr
 lsr
 bcs .step
 lda !arpn
 beq .step
 inc !arpi
 lda !arpi
 cmp #$04
 bne +
 stz !arpi
+ lda !arpt
 asl
 asl
 ora !arpi
 rep #$20
 and #$00ff
 tay
 %a8()
 lda .ar,y
 clc
 adc !arpn
 xba
 lda #$01
 tax
 lda #$09
 jsr Spc
.step
 inc !mf
 lda !mf
 cmp #$06
 bne .x
 stz !mf
 rep #$20
 lda !slot
 and #$00ff
 asl
 tay
 lda !ms
 inc
 cmp SceneMs+2,y
 bcc +
 lda SceneMs,y       ; held scenes loop their own patterns
+ sta !ms
 %a8()
.x rts
.on
 phx
 tax
 lda #$01
 jsr Spc
 plx
 rts
.drum dw $3c04|(4<<3),$3c04|(5<<3),$4304|(5<<3),$3c04|(19<<3)
.ar db 0,4,7,12, 0,3,7,12

; ================================================================= sprites
Spr:                 ; sx 16 signed, sy, stl, sat, ssz (2 = 16x16). keeps Y
 ldx !oi
 cpx #$0190
 bcs .x
 %a16()
 lda !sx
 cmp #$fff1
 bcs +
 cmp #$0100
 bcs .x8
+ %a8()
 sta !OAM,x
 lda !sy
 sta !OAM+1,x
 lda !stl
 sta !OAM+2,x
 lda !sat
 sta !OAM+3,x
 lda !sx+1
 and #$01
 ora !ssz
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
.x8
 %a8()
.x rts

OamEnd:
 ldx !oi
 lda #$e0
- cpx !oio
 bcs +
 sta !OAM+1,x
 inx
 inx
 inx
 inx
 bra -
+ ldx !oi
 stx !oio
 ldx !on
 stz !OHI,x
 stz !OHI+1,x
 stz !OHI+2,x
 ldx #$0000
 ldy #$0000
.p lda !OHI+3,x
 asl
 asl
 ora !OHI+2,x
 asl
 asl
 ora !OHI+1,x
 asl
 asl
 ora !OHI,x
 sta !OAM+$200,y
 inx
 inx
 inx
 inx
 iny
 cpx !on
 bcc .p
 rts

; ================================================================= time: every scene has a length; the pad holds it, Start skips
Timeline:
 stz !adv
 lda !trans
 cmp #$02
 beq .go
.go inc !adv
 ldx !st
 inx
 stx !st
 inc !sb
 lda !sb
 cmp #96
 bcc .hold
 stz !sb
.hold rts

Trans:
 lda !trans
 bne +
 rep #$20
 lda !slot
 and #$00ff
 asl
 tax
 lda SceneLen,x
 sec
 sbc #4
 cmp !st
 %a8()
 bcs .r
 lda #$01
 sta !trans
.r rts
+ cmp #$02
 beq .load
 bcs .open
 lda !bri            ; out in three frames, in in five
 sec
 sbc #$05
 bcs +
 lda #$00
+ sta !bri
 bne .r
 lda #$02
 sta !trans
 stz !lstep
 lda !slot
 inc
 cmp #!SLOTS
 bne +
 lda #$00
+ sta !slot
 jsr Pick
 jmp PreMode
.open
 lda !bri
 clc
 adc #$03
 cmp #$0f
 bcc +
 lda #$0f
 stz !trans
+ sta !bri
 rts
.load
 rep #$20
 lda !scene
 and #$00ff
 asl
 tax
 lda !lstep
 and #$00ff
 sta !t4
 bne .go
 lda !slot
 and #$00ff
 asl
 tay
 lda SlotT0,y
 sta !st
 lda SceneMs,y
 sta !ms
 stz !pages
 ldy #$0010
- lda #$0000
 sta !HP-2,y
 dey
 dey
 bne -
 %a8()
 stz $2133
 stz !mf
 stz !mb
 stz !sb
 stz !bri
 stz !hdm
 lda #211
 sta !capy
 stz !capn
 ldy #108
 lda #$e0
- sta !OAM+(100*4)-4+1,y
 dey
 dey
 dey
 dey
 bne -
 lda #$31
 sta !fatt
.go %a8()
 inc !lstep
 phx
 jsr (SceneIni,x)
 plx
 lda !lstep
 cmp #$04
 bne .r2
 lda #$03
 sta !trans
.r2 rts

; ---- X = source, A = bank, Y = length, dst = vram word address
Vram:
 stx $4302
 sta $4304
 sty $4305
 ldx !dst
 stx $2116
 ldx #$1801
 stx $4300
 lda #$01
 sta $420b
 rts
VramHi:
 stx $4302
 sta $4304
 sty $4305
 ldx !dst
 stx $2116
 ldx #$1900
 stx $4300
 lda #$01
 sta $420b
 rts
VramLo:
 stx $4302
 sta $4304
 sty $4305
 stz $2115
 ldx !dst
 stx $2116
 ldx #$1800
 stx $4300
 lda #$01
 sta $420b
 lda #$80
 sta $2115
 rts
macro vram(label,len,to)
 ldx #<to>
 stx !dst
 ldx #<label>
 lda.b #<label>>>16
 ldy #<len>
 jsr Vram
endmacro
macro palette(label)
 ldx #$01fe
 %a16()
- lda.l <label>,x
 sta !PAL,x
 dex
 dex
 bpl -
 %a8()
 lda #$01
 sta !pdirty
endmacro
macro hdma(ch,mode,reg,label)
 lda #<mode>
 sta $4300+(<ch>*16)
 lda #<reg>
 sta $4301+(<ch>*16)
 ldx #<label>
 stx $4302+(<ch>*16)
 lda.b #<label>>>16
 sta $4304+(<ch>*16)
endmacro

; ================================================================= a few words at the bottom, letter by letter
Scroller:             ; each letter is written once, into the last sprites of the list, and stays there
 lda !capn
 bmi .x
 rep #$20
 and #$00ff
 asl
 adc #$000a
 cmp !st
 bcc .go
 %a8()
.x rts
.go lda !slot
 and #$00ff
 asl
 tax
 lda !capn
 and #$00ff
 sta !t0
 sec
 adc Words,x
 tay
 lda Words,x
 tax
 %a8()
 lda $0000,x
 sta !t1              ; where the line starts
 lda $0000,y
 cmp #$ff
 bne +
 sta !capn
 rts
+ clc
 adc #$40
 sta !t2
 rep #$20
 lda !t0
 asl
 asl
 tax
 lda !t0
 asl
 asl
 asl
 %a8()
 clc
 adc !t1
 sta !OAM+(100*4),x
 lda !t2              ; a space costs no sprite
 cmp #$40
 beq .sp
 lda !capy
 sta !OAM+(100*4)+1,x
 lda !t2
 sta !OAM+(100*4)+2,x
 lda #$31
 sta !OAM+(100*4)+3,x
.sp inc !capn
 rts

Smul: ;m16
 lda !mx
 eor !my
 sta !cry
 sep #$20
 lda !my
 bpl +
 eor #$ff
 inc
+ sta $4202
 rep #$20
 lda !mx
 bpl +
 eor #$ffff
 inc
+ sep #$20
 sta $4203
 xba
 nop
 nop
 nop
 ldx $4216
 sta $4203
 rep #$20
 txa
 xba
 and #$00ff
 clc
 adc $4216
 ldx !cry
 bpl +
 eor #$ffff
 inc
+ rts


incsrc balls.asm
incsrc statue.asm
incsrc sea.asm
incsrc head.asm
incsrc silk.asm
!NBALL = 3
incsrc man.asm
incsrc ../build/blast_dat.inc
incsrc cv.asm
incsrc blast.asm
incsrc ../build/wine_def.inc
incsrc wine.asm
incsrc ../build/wall_dat.inc
incsrc wall.asm
incsrc ../build/fire_def.inc
incsrc fire.asm
incsrc ../build/hair_def.inc
incsrc hair.asm
incsrc face.asm
incsrc ../build/text.inc
incsrc ../build/balls_dat.inc
incsrc ../build/statue_dat.inc
incsrc ../build/sea_dat.inc
incsrc ../build/man_cam.inc
print "bank 0 ends at ",pc
assert pc() <= $00ffb0

org $00ffb0
 db "ZAKIMP",0,0,0,0,0,0,0,0,0,0
org $00ffc0
 db "IMPOSSIBLE           "
 db $30,$00,$0c,$00,$00,$00,$00
 dw $ffff,$0000
org $00ffe4
 dw IRQ,IRQ,IRQ,NMI,$0000,IRQ
org $00fff4
 dw IRQ,$0000,IRQ,IRQ,Reset,IRQ

org $018000
SpcCode: incbin ../build/driver.bin
SpcCodeE:
SmpDir: incbin ../build/smp_dir.bin
SmpDirE:
Smp: incbin ../build/smp.bin
SmpE:
Songs: incbin ../build/songs.bin
org $028000
incsrc ../build/xor.asm
print "xor code ends at ",pc
incsrc ../build/hair_x02.asm
assert pc() <= $02ffff
org $038000
FloorMap: incbin ../build/floor_map.bin
FloorChr: incbin ../build/floor_chr.bin
BallObj: incbin ../build/ball_obj.bin
org $048000
Page0: incbin ../build/page0.bin
Page1: incbin ../build/page1.bin
Page2: incbin ../build/page2.bin
Pb0: incbin ../build/pb0.bin
Pb1: incbin ../build/pb1.bin
org $058000
Pb2: incbin ../build/pb2.bin
BallC10: incbin ../build/ball_c10.bin
BallC11: incbin ../build/ball_c11.bin
BallC12: incbin ../build/ball_c12.bin
BallC20: incbin ../build/ball_c20.bin
BallC21: incbin ../build/ball_c21.bin
BallC22: incbin ../build/ball_c22.bin
BallPal0: incbin ../build/ball_pal0.bin
BallPal1: incbin ../build/ball_pal1.bin
BallPal2: incbin ../build/ball_pal2.bin
M7A: incbin ../build/m7a.bin
M7D: incbin ../build/m7d.bin
BallTM: incbin ../build/ball_tm.bin
!b = 0
while !b < 40            ; (the first two cells of the big ball are sky, nothing to look up)
if !b >= 2
org ($10+!b)*$10000+$8000
 incbin ../build/ball_u.bin:(!b*$8000)..((!b+1)*$8000)
endif
!b #= !b+1
endwhile
!b = 0
while !b < 20
if !b >= 1
org ($40+!b)*$10000+$8000
 incbin ../build/ball_v.bin:(!b*$8000)..((!b+1)*$8000)
endif
!b #= !b+1
endwhile
org $068000
StatT: incbin ../build/statue_t.bin:0..$7000
StatM: incbin ../build/statue_m.bin
org $078000
StatT2: incbin ../build/statue_t.bin:$7000..$e000
org $088000
StatL: incbin ../build/statue_l.bin:0..$8000
org $098000
 incbin ../build/statue_l.bin:$8000..$10000
org $0a8000
StatR: incbin ../build/statue_r.bin
StatObj: incbin ../build/statue_obj.bin
StatW: incbin ../build/statue_w.bin
incsrc ../build/wine_x0a.asm
assert pc() <= $0affff
!b = 0
while !b < 10            ; the first sheet must sit where low memory is in reach too
if !b < 4
!bk #= $3c+!b
elseif !b < 6
!bk #= $0b+!b-4
else
!bk #= $56+!b
endif
org !bk*$10000+$8000
 incbin ../build/sea_w.bin:(!b*$8000)..((!b+1)*$8000)
!b #= !b+1
endwhile
org $608000
incsrc ../build/sea_p10.asm
print "p1 a ends ",pc
incsrc ../build/wine_x60.asm
assert pc() <= $60ffff
org $618000
incsrc ../build/sea_p11.asm
print "p1 b ends ",pc
incsrc ../build/wine_x61.asm
assert pc() <= $61ffff
org $628000
incsrc ../build/sea_p12.asm
print "p1 c ends ",pc
incsrc ../build/wine_x62.asm
assert pc() <= $62ffff
org $638000
incsrc sea2.asm
incsrc ../build/sea_col.inc
incsrc ../build/sea_p2.asm
print "p2 ends ",pc
org $648000
SeaTab: incbin ../build/sea_tab.bin
org $658000
SeaM: incbin ../build/sea_m.bin
SeaObj: incbin ../build/sea_obj.bin
SeaPal: incbin ../build/sea_pal.bin
SeaHz: incbin ../build/sea_hz.bin
org $668000
incsrc ../build/head_r1.asm
print "head r1 ends ",pc
incsrc ../build/wine_x66.asm
assert pc() <= $66ffff
org $678000
incsrc ../build/head_r2.asm
print "head r2 ends ",pc
ManStepL: jsr ManStep
 rtl
incsrc ../build/man_step.asm
ManMindL: jsr ManMind
 rtl
incsrc ../build/man_mind.asm
print "man step ends ",pc
assert pc() <= $67ffff
org $688000
HeadC0: incbin ../build/head_c.bin:0..$8000
org $698000
HeadC1: incbin ../build/head_c.bin:$8000..$10000
org $6a8000
HeadX: incbin ../build/head_x.bin
org $6b8000
 incbin ../build/head_d0.bin
org $6c8000
 incbin ../build/head_d1.bin
org $6d8000
HeadB:
!b = 0
while !b < 256
 db $eb+(!b/128)
!b #= !b+1
endwhile
HeadP: incbin ../build/head_p.bin
HeadPal: incbin ../build/head_pal.bin
HeadG: incbin ../build/head_g.bin
incsrc ../build/wine_x6d.asm
assert pc() <= $6dffff
org $6e8000
HeadM: incbin ../build/head_m.bin
incsrc man2.asm
incsrc ../build/man_span.asm
incsrc ../build/man_dat.inc
print "man ends ",pc
assert pc() <= $6effff
org $708000
 incbin ../build/silk_t1.bin
org $718000
 incbin ../build/silk_t4.bin
org $728000
incsrc ../build/silk_d0.asm
incsrc ../build/silk_net.asm
print "silk a ends ",pc
org $738000
incsrc ../build/silk_d1.asm
incsrc ../build/silk_s.asm
print "silk b ends ",pc
org $748000
incsrc silk2.asm
incsrc ../build/silk_r0.asm
incsrc ../build/silk_r1.asm
SilkC: incbin ../build/silk_c.bin
SilkZ: incbin ../build/silk_z.bin
SilkPal: incbin ../build/silk_pal.bin
SilkG: incbin ../build/silk_g.bin
incsrc ../build/silk_dat.inc
print "silk c ends ",pc
incsrc ../build/hair_x74.asm
assert pc() <= $74ffff
org $758000
SilkM: incbin ../build/silk_m.bin
ManM: incbin ../build/man_m.bin
!b = 0
while !b < 5
org ($76+!b)*$10000+$8000
 incbin ../build/man_p!b.bin
!b #= !b+1
endwhile
org $7b8000
 incbin ../build/man_t.bin
org $ff8000
 incbin ../build/man_k.bin
incsrc ../build/man_x05.asm
incsrc ../build/man_x58.asm
incsrc ../build/man_x5a.asm
org $568000
incsrc ../build/blast0.asm
ManLookL: jsr ManLook
 rtl
incsrc ../build/man_look.asm
print "blast a ends ",pc
org $578000
incsrc ../build/blast1.asm
print "blast b ends ",pc
org $908000
incsrc ../build/hair_x90.asm
assert pc() <= $90ffff
org $c08000
incsrc hair2.asm
incsrc ../build/hair_code.asm
HairPal: incbin ../build/hair_pal.bin
HairG: incbin ../build/hair_g.bin
print "hair code ends ",pc
org $918000
incsrc wine2.asm
incsrc ../build/wine_sim.asm
print "wine code ends ",pc
org $d58000
incsrc ../build/wine_rows.asm
print "wine rows end ",pc
org $8f8000
incsrc ../build/wine_tab.asm
print "wine tables end ",pc
org $d88000
WinePal: incbin ../build/wine_pal.bin
WineG: incbin ../build/wine_g.bin
WineBody: incbin ../build/wine_body.bin
incsrc ../build/wine_hand.asm
print "wine hand ends ",pc
org $db8000
incsrc ../build/wine_pic.asm
print "wine pictures end ",pc
incsrc ../build/fire_ball.asm
print "fire ball ends ",pc
assert pc() <= $dbffff
org $fd8000
incsrc ../build/wine_x7d.asm
org $fe8000
incsrc ../build/wine_xfe.asm
org $7c8000
WallObj: incbin ../build/wall_obj.bin
WallPal: incbin ../build/wall_pal.bin
WallG: incbin ../build/wall_g.bin
incsrc ../build/wine_x7c.asm
assert pc() <= $7cffff
org $6f8000
incsrc fire2.asm
FireR: incbin ../build/fire_r.bin
FireS: incbin ../build/fire_s.bin
FireObj: incbin ../build/fire_obj.bin
FirePal: incbin ../build/fire_pal.bin
FireG: incbin ../build/fire_g.bin
print "fire ends ",pc
incsrc ../build/wine_x6f.asm
assert pc() <= $6fffff
org $388000
incsrc ../build/hair_x38.asm
assert pc() <= $38ffff
org $398000
incsrc ../build/hair_x39.asm
ManObj: incbin ../build/man_obj.bin
ManPal: incbin ../build/man_pal.bin
ManG: incbin ../build/man_g.bin
assert pc() <= $39ffff
org $3a8000
incsrc ../build/hair_x3a.asm
org $3b8000
incsrc ../build/hair_x3b.asm
org $0d8000
incsrc ../build/wine_x0d.asm
assert pc() <= $0dffff
org $598000
incsrc ../build/face0.asm
print "face 0 ends ",pc
org $5a8000
incsrc ../build/face1.asm
print "face 1 ends ",pc
org $5b8000
incsrc ../build/face2.asm
print "face 2 ends ",pc
org $548000
incsrc ../build/face_def.inc
incsrc face2.asm
incsrc ../build/face_a.asm
incsrc ../build/face_b.asm
print "face mix ends ",pc
org $0e8000
incsrc ../build/face_dat.inc
FacePal: incbin ../build/face_pal.bin
FaceG: incbin ../build/face_g.bin
incsrc ../build/wine_x0e.asm
assert pc() <= $0effff
org $ffffff             ; a full 4 MB, as the header says
 db $00
