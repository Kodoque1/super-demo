; ================================================================= 11. long hair. eighteen locks of five stiff pieces hang from a head that spins, bows and is thrown back; seven more lie between them.
; every point flies on, then every piece turns to where the point wants to go, to how the piece above it lies and to how the hair grows, and gets its length back. all of it runs in the background (hair2.asm)
!hpend = $e0         ; a picture waits for its moment
!hsince = $e2
!hup = $e4
UpHair:              ; 60 times a second: pictures at an even pace, nothing else moves the frame
 inc !hsince
 lda !hpend
 beq .n
 lda !crdy
 bne .n
 lda !hsince
 cmp #!HSTEP
 bcc .n
 sbc #!HSTEP          ; a late picture is made up for by the next ones
 cmp #!HSTEP
 bcc +
 lda #!HSTEP-1
+ sta !hsince
 stz !hpend
 lda !hup
 sta !cup
 lda #$01
 sta !crdy
.n rts
TkHair:
 jml HairTask|$800000
