; ================================================================= shared by the scenes that draw into memory: a 128 x 88 picture, two dots wide and high on screen, 176 lines of the frame.
; the renderer runs in the background and hands finished pictures over; everything here runs 60 times a second.
!crdy = $60          ; a finished picture waits
!cup = $61           ; high byte of where it is
!cpc = $62           ; pictures so far
!cbuf = $64          ; the one being drawn: $3000 or $9000
!csx = $66           ; where the middle of the picture is on screen
!csy = $68
!ctu = $6a           ; turn, 256 = full circle, signed 8.8
!csc = $6c           ; size: 128 = two dots, smaller = bigger
!cfr = $6e           ; frames owed to the simulation
!cma = $1f20        ; matrix
!cpa = $fe
; scenes use $70-$fd

!CV0 = 8

macro cvscene(pal,grad,cap,task,tick)
 dw <pal>
 db <pal>>>16
 dw <grad>
 db <grad>>>16
 db <cap>
 dw <task>
 dw <tick>
endmacro

CvIndex:             ; X = this scene's row in CvTab
 rep #$20
 lda !scene
 and #$00ff
 sec
 sbc #!CV0
 sta !t0
 asl
 asl
 asl
 adc !t0
 adc !t0
 adc !t0
 tax
 %a8()
 rts

InCv:
 lda !t4
 bne .s1
 ldx #$0000
 stx !dst
 ldx #ManM
 lda.b #ManM>>16
 ldy #$4000
 jsr VramLo
 %vram(StatObj,2048,$5400)
 %vram(WallObj,2048,$4000)
 %vram(FireObj,2048,$4400)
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
+ jsr CvIndex
 ldy CvTab,x
 sty !src
 lda CvTab+2,x
 sta !src+2
 phx
 ldy #$01fe
 rep #$20
- lda [!src],y
 sta !PAL,y
 dey
 dey
 bpl -
 %a8()
 plx
 lda #$01
 sta !pdirty
 lda #$03
 sta $4360
 lda #$21
 sta $4361
 ldy CvTab+3,x
 sty $4362
 lda CvTab+5,x
 sta $4364
 lda CvTab+6,x
 sta !capy
 ldy CvTab+7,x
 sty !bgp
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
 lda #$c0
 sta !hdm
 lda #$fe
 sta !lbox
 rep #$20
 ldx #$009e
- stz $60,x
 dex
 dex
 bpl -
 ldx #$05fe
- stz $0800,x
 dex
 dex
 bpl -
 lda #$3000
 sta !cbuf
 lda #128
 sta !csx
 sta !csc
 lda #112
 sta !csy
 lda #201
 sta !irql
 lda #CvUp
 sta !uph
 %a8()
 rts
.zero db 0
.tab db 24,$80,127,0,49,0,1,$80,0

CvUp:
 lda !crdy
 beq .no
 lda #$8c
 sta $2115
 ldx #$1900
 stx $4300
 stz $4302
 lda !cup
 sta $4303
 lda #$7f
 sta $4304
 ldx #11264
 stx $4305
 ldx #$0000
 stx $2116
 lda #$01
 sta $420b
 stz !crdy
 rep #$20
 inc !cpc
 %a8()
.no ldx #$0000         ; four registers, two bytes each
 ldy #$211b
 sty !src
- ldy #$0000
 lda !cma,x
 sta (!src),y
 lda !cma+1,x
 sta (!src),y
 inc !src
 inx
 inx
 cpx #$0008
 bne -
 rts

UpCv:
 inc !cfr
 rep #$20
 lda !cpc
 bne +
 %a8()
 stz !bri
 rep #$20
+ ; ---- the last picture, moved, turned and sized for this very frame (it lies on its side in video memory)
 lda !ctu+1
 and #$00ff
 tax
 %a8()
 lda cos256,x
 xba
 txa
 sec
 sbc #$40
 rep #$20
 pha
 and #$00ff
 tax
 pla
 xba
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !mx
 lda !csc
 sta !my
 phx
 jsr Smul
 asl
 plx
 sta !cma+2
 sta !cma+4
 %a8()
 lda cos256,x
 rep #$20
 and #$00ff
 cmp #$0080
 bcc +
 ora #$ff00
+ sta !mx
 lda !csc
 sta !my
 jsr Smul
 asl
 sta !cma
 eor #$ffff
 inc
 sta !cma+6
 lda #320+44
 sta !M7+4
 sec
 sbc !csx
 sta !M7
 lda #320+64
 sta !M7+6
 sec
 sbc !csy
 sta !M7+2
 %a8()
 jsr CvIndex
 jmp (CvTab+9,x)

; ---- for the renderers
CvWipe:              ; empty the picture, in small bites so the interrupt is never late
 php
 sep #$20
 stz $2181
 lda !cbuf+1
 sta $2182
 lda #$01
 sta $2183
 ldx #$8008
 stx $4310
 ldx #InCv_zero
 stx $4312
 lda.b #InCv_zero>>16
 sta $4314
 ldy #22
- ldx #512
 stx $4315
 lda #$02
 sta $420b
 dey
 bne -
 plp
 rts
CvShow:              ; hand over, wait for the other half of the memory
 php
 sep #$20
- lda !crdy
 bne -
 lda !cbuf+1
 sta !cup
 eor #$a0
 sta !cbuf+1
 lda #$01
 sta !crdy
 plp
 rts
CvPace:              ; wait until !t frames of simulation are due: A = frames per step. keeps at most one step of debt
 php
 sep #$20
 sta !cpa
- lda !cfr
 cmp !cpa
 bcc -
 sbc !cpa
 cmp !cpa
 bcc +
 lda #$00
+ sta !cfr
 plp
 rts

CvWipeL:
 jsr CvWipe
 rtl
CvShowL:
 jsr CvShow
 rtl
CvPaceL:
 jsr CvPace
 rtl

CvTab:
 %cvscene(HeadPal,HeadG,185,TkBlast,UpBlast)
 %cvscene(WinePal,WineG,185,TkWine,UpWine)
 %cvscene(WallPal,WallG,185,TkWall,UpWall)
 %cvscene(FirePal,FireG,185,TkFire,UpFire)
 %cvscene(HairPal,HairG,185,TkHair,UpHair)
 %cvscene(FacePal,FaceG,185,TkFace,UpFace)
