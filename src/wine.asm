; ================================================================= 8. red wine. eleven upright planes of eleven water columns: the higher of two neighbours pushes wine into the lower one, inside every plane and from plane to plane.
; the surface over all of them is lit and drawn from the far wall to the near one. all of it runs in the background (wine2.asm)
!wpend = $c8         ; a picture waits for its moment
!wsince = $ca
!wup = $cc
UpWine:              ; 60 times a second: the hand, the room, and pictures at an even pace
 inc !wsince
 lda !wpend
 beq .n
 lda !crdy
 bne .n
 lda !wsince
 cmp.b #!WSTEP
 bcc .n
 sbc.b #!WSTEP        ; a late picture is made up for by the next ones
 cmp.b #!WSTEP
 bcc +
 lda.b #!WSTEP-1
+ sta !wsince
 stz !wpend
 lda !wup
 sta !cup
 lda #$01
 sta !crdy
.n lda #$40           ; two layers from one picture: wine is solid, glass adds its light to the room behind it
 sta $2133
 lda #$13
 sta $212c
 lda #$22
 sta $2131
 lda #$02
 sta $4360
 stz $4350
 lda #$32
 sta $4361
 sta $4351
 lda.b #WineGr>>16
 sta $4364
 sta $4354
 lda #$e0
 sta !hdm
 rep #$20
 lda !cpc
 beq +
 dec
+ asl
 asl
 tax
 lda.l WineGr,x
 sta $4362
 lda.l WineGr+2,x
 sta $4352
 lda !st
 asl
 asl
 asl
 tax
 lda.l WineHand,x
 sta !cma
 eor #$ffff
 inc
 sta !cma+6
 lda.l WineHand+2,x
 sta !cma+2
 sta !cma+4
 lda.l WineHand+4,x
 sta !M7
 lda.l WineHand+6,x
 sta !M7+2
 %a8()
 rts
TkWine:
 jml WineTask|$800000
