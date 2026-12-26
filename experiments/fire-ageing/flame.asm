; A flame that ages by colour changes only.
;
; The picture is sent to the video chip once and never touched again.
; Every dot holds a number that says when it was lit: 128 minus its age.
; All that moves is one variable, Clock. Read this file from top to bottom.
;
; Words used below
;   register  a fixed address that is wired to a chip instead of memory
;   DMA       a copying machine: tell it from, to and how many, and it copies
;             faster than the processor could
;   vblank    the pause after each picture (60 a second) while the TV beam
;             travels back up; the video chip only takes new data then
;   palette   the video chip's list of 256 colours; a dot is a number in it

lorom
optimize dp always      ; use the short form for addresses below $100

!SPEED = 3              ; how many pictures (1/60 s) it takes to get one age older
!LAST  = 96             ; the oldest clock value: all is dark by then, start again

Clock = $10             ; how much time has passed for the flame
Wait  = $12             ; counts pictures until the clock ticks

org $008000
Start:
 sei                    ; no interrupts while we set up
 clc
 xce                    ; leave the old 6502 mode, become a real 65816
 rep #$38               ; A, X and Y hold 16 bits, ordinary (not decimal) sums
 ldx #$1fff
 txs                    ; the stack lives at the end of low memory
 lda #$0000
 tcd                    ; short addresses start at 0
 sep #$20               ; from here on A holds 8 bits, X and Y keep 16

 lda #$80
 sta $2100              ; screen off, so we may write to video memory at any time
 stz $420c              ; no DMA during the picture
 ldx #$0032             ; put zero in all video registers, twice because
-                       ; some of them take two bytes, one after the other
 stz $2101,x
 stz $2101,x
 dex
 bpl -
 lda #$e0
 sta $2132              ; the backdrop tint is black

; ---- the video mode: "mode 7", one big picture that can be zoomed
 lda #$07
 sta $2105
 lda #$80
 sta $211a              ; outside the picture: nothing, do not repeat it
 lda #$01
 sta $212c              ; show background layer 1
 lda #108               ; zoom: one screen dot is 108/256 of a picture dot
 sta $211b
 stz $211b
 sta $211e
 stz $211e
 lda #64                ; the point we zoom around: the foot of the flame
 sta $211f
 stz $211f
 lda #80
 sta $2120
 stz $2120
 lda.b #64-128          ; and where it goes: middle of the screen, at the bottom
 sta $210d
 lda.b #(64-128)>>8
 sta $210d
 lda.b #80-224
 sta $210e
 lda.b #(80-224)>>8
 sta $210e

; ---- send the picture: once, here, and never again
 lda #$80
 sta $2115              ; video memory: go to the next place after every two bytes
 ldx #$0000
 stx $2116              ; start at the beginning
 lda #$01
 sta $4300              ; DMA pattern: two bytes to two registers, $2118 and $2119
 lda #$18
 sta $4301              ; to
 ldx #Picture
 stx $4302              ; from
 lda.b #bank(Picture)
 sta $4304
 ldx #$8000
 stx $4305              ; how many bytes
 lda #$01
 sta $420b              ; go

 ldx #$0000
 stx Clock
 lda #!SPEED
 sta Wait
 lda #$81
 sta $4200              ; tell us about every vblank, and read the pad for us

; ---- the whole animation
Loop:
 wai                    ; sleep until the next vblank

 ; Lay a window of 128 colours on the long strip in colours.asm.
 ; One step along the strip makes every dot one age older.
 rep #$20               ; A holds 16 bits
 lda.w #127             ; .w: a number of 16 bits, to match
 sec
 sbc Clock
 asl                    ; times 2, a colour takes two bytes
 clc
 adc #Strip
 sta $4302              ; from: the place on the strip
 sep #$20               ; A holds 8 bits
 lda.b #bank(Strip)
 sta $4304
 stz $4300              ; DMA pattern: one byte after the other to one register
 lda #$22
 sta $4301              ; to: $2122, the palette
 stz $2121              ; start with colour 0
 ldx #256
 stx $4305              ; how many bytes: 128 colours
 lda #$01
 sta $420b              ; go

 lda #$0f
 sta $2100              ; screen on, full brightness

- lda $4212
 lsr
 bcs -                  ; wait until the pad has been read

 dec Wait
 bne Loop               ; not yet time for the clock to tick
 lda #!SPEED
 sta Wait

 lda $4219              ; the top bit of this byte is the B button
 bmi .back
 inc Clock              ; time goes on
 lda Clock
 cmp #!LAST
 bne Loop
 stz Clock              ; all burnt out: light it again
 bra Loop
.back
 lda Clock
 beq Loop               ; as young as it gets
 dec Clock              ; time goes backwards
 bra Loop

Vblank:                 ; wai has woken up, there is nothing else to do
 rti

incsrc colours.asm

; ---- the cartridge's label, and where the processor starts
org $00ffc0
 db "FLAME AGES BY COLOUR "
 db $20,$00,$06,$00,$01,$00,$00
 dw $ffff,$0000
org $00ffea
 dw Vblank
org $00fffc
 dw Start

org $018000
Picture: incbin picture.bin
