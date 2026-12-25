; Capsule Lab sound driver (SPC700) - and the water simulator.
; In pond mode the S-DSP echo unit IS the wave solver: 512 cells per channel, one 8-tap
; convolution per 16 ms pass, left channel = left duck, right channel = right duck.
norom
warnings disable Wfeature_deprecated
math pri on
arch spc700
org $000000
base $0200

!seq = $00
!cmd = $01
!pa = $02
!pb = $03
!ptr = $04
!front = $06          ; offset of the newest snapshot (0 or $80)
!state = $07          ; 0 idle, 1 clearing echo ram, 2 settling, 3/4 calibrating, 5 water running
!mode = $08
!wait = $09
!spL = $0a
!spR = $0b
!kof = $0c
!tok = $0d
!cnt = $0e
!tmp = $0f
!vox = $10
!page = $11

!ECHO = $d800
!SNAP = $1700

macro dsp(r,v)
 mov $f2,#<r>
 mov $f3,#<v>
endmacro

start:
 clrp
 mov x,#$cf
 mov sp,x
 mov a,#$00
 mov x,#$00
.z mov (x+),a
 cmp x,#$20
 bne .z
 mov $f1,#$00
 %dsp($6c,$20)      ; echo writes off
 %dsp($4c,$00)
 %dsp($5c,$ff)
 %dsp($0c,$68)
 %dsp($1c,$68)
 %dsp($2c,$00)
 %dsp($3c,$00)
 %dsp($0d,$00)
 %dsp($2d,$00)
 %dsp($3d,$00)
 %dsp($4d,$00)
 %dsp($5d,$18)
 %dsp($6d,!ECHO/256)
 %dsp($7d,$01)
 mov $fa,#128       ; both timers: 128 ticks of 8 kHz = 512 samples = exactly one echo pass
 mov $fb,#128
 mov $f1,#$03
 mov $f4,#$00
 mov $f5,#$a5       ; "driver alive"

main:
 mov a,$f4
 cmp a,!seq
 beq .idle
 cmp a,$f4
 bne main
 mov !tmp,a
 mov !cmd,$f5
 mov !pa,$f6
 mov !pb,$f7
 mov !seq,!tmp
 mov a,!cmd
 cmp a,#$06
 beq .stream
 asl a
 mov x,a
 call docmd
 mov $f4,!seq
.idle
 call poll
 bra main
.stream
 jmp stream

docmd:
 jmp (cmds+x)
cmds: dw nop_,keyon,keyoff,setmode,splash,evol,nop_,getenv,allof,setpitch

nop_: ret

; --- 1: key on. a = voice | instrument<<3, b = note
keyon:
 mov a,!pa
 and a,#$07
 mov x,a
 mov a,bit+x
 mov !vox,a
 eor a,#$ff
 and a,!kof
 mov !kof,a
 mov $f2,#$5c
 mov $f3,a
 mov a,x
 xcn a
 mov $f2,a          ; voice base register
 mov a,!pa
 lsr a
 lsr a
 lsr a
 mov y,#$05
 mul ya
 mov y,a            ; instrument offset
 mov a,ins+3+y
 mov $f3,a          ; vol L
 inc $f2
 mov a,ins+4+y
 mov $f3,a
 inc $f2
 mov a,!pb
 asl a
 mov x,a
 mov a,pitch+x
 mov $f3,a
 inc $f2
 mov a,pitch+1+x
 mov $f3,a
 inc $f2
 mov a,ins+0+y
 mov $f3,a
 inc $f2
 mov a,ins+1+y
 mov $f3,a
 inc $f2
 mov a,ins+2+y
 mov $f3,a
 mov $f2,#$4c
 mov $f3,!vox
 ret

; --- 9: pitch only, for arpeggios. a = voice, b = note
setpitch:
 mov a,!pa
 xcn a
 or a,#$02
 mov $f2,a
 mov a,!pb
 asl a
 mov x,a
 mov a,pitch+x
 mov $f3,a
 inc $f2
 mov a,pitch+1+x
 mov $f3,a
 ret

keyoff:
 mov x,!pa
 mov a,bit+x
 or a,!kof
 mov !kof,a
 mov $f2,#$5c
 mov $f3,a
 ret

allof:
 mov !kof,#$ff
 %dsp($5c,$ff)
 ret

splash:
 mov a,!pa
 lsr a
 bcc .r
 mov !spL,#$01
.r lsr a
 bcc .d
 mov !spR,#$01
.d ret

evol:
 mov $f2,#$2c
 mov $f3,!pa
 mov $f2,#$3c
 mov $f3,!pb
 ret

getenv:
 mov $f2,#$58
 mov $f5,$f3
 mov $f2,#$68
 mov $f6,$f3
 mov $f2,#$78
 mov $f7,$f3
 ret

; --- 3: a = 0 machine reverb, 1 water, 2 choir hall
setmode:
 mov !mode,!pa
 %dsp($6c,$20)
 %dsp($0d,$00)
 %dsp($2c,$00)
 %dsp($3c,$00)
 %dsp($4d,$00)
 mov a,#$00
 mov x,#$0f
.f mov $f2,x
 mov $f3,a
 mov a,x
 clrc
 adc a,#$10
 mov x,a
 mov a,#$00
 cmp x,#$8f
 bne .f
 mov x,!mode
 mov a,edls+x
 mov $f2,#$7d
 mov $f3,a
 mov !page,#!ECHO/256
 mov !ptr,#$00
 mov !spL,#$00
 mov !spR,#$00
 mov !state,#$01
 ret

; ------------------------------------------------------------------ background work
poll:
 mov a,!state
 beq .r
 asl a
 mov x,a
 jmp (.t+x)
.r ret
.t dw .r,clear,settle,cal0,cal1,water

clear:                      ; a quarter page of echo ram per call, so commands never wait long
 mov !ptr+1,!page
 mov y,#$40
 mov a,#$00
.l dec y
 mov (!ptr)+y,a
 bne .l
 mov a,!ptr
 clrc
 adc a,#$40
 mov !ptr,a
 bne .x
 inc !page
 mov x,!mode
 mov a,ends+x
 cmp a,!page
 bne .x
 mov !state,#$02
 mov !wait,#$07
 mov a,$fd
.x ret

settle:
 mov a,$fd
 beq .x
 dbnz !wait,.x
 mov x,!mode
 cmp x,#$01
 beq .w
 mov a,efbs+x : mov $f2,#$0d : mov $f3,a
 mov a,evols+x : mov $f2,#$2c : mov $f3,a : mov $f2,#$3c : mov $f3,a
 mov a,eons+x : mov $f2,#$4d : mov $f3,a
 %dsp($0f,$28)
 %dsp($1f,$2c)
 %dsp($2f,$1c)
 %dsp($3f,$08)
 %dsp($6c,$00)
 mov !state,#$00
.x ret
.w
 %dsp($6c,$00)              ; writes on, everything zero: the DSP wipes cells as it goes past
 mov a,#$55
 mov !ECHO+400*4+1,a
 mov !state,#$03
 ret

cal0:                       ; cell 400 wiped -> the write head is here, start timer 0 on it
 mov a,!ECHO+400*4+1
 bne .x
 mov $f1,#$00
 mov $f1,#$01
 mov a,#$55
 mov !ECHO+100*4+1,a
 mov !state,#$04
.x ret

cal1:                       ; same for cell 100 and timer 1, then let the water go
 mov a,!ECHO+100*4+1
 bne .x
 mov $f1,#$03
 mov a,$fd
 mov a,$fe
 mov x,#$00
 mov y,#$0f
.f mov $f2,y
 mov a,fir+x
 mov $f3,a
 mov a,y
 clrc
 adc a,#$10
 mov y,a
 inc x
 cmp x,#$08
 bne .f
 %dsp($0d,$80)              ; feedback -128/128 = exactly -1, with negated taps: lossless loop
 mov !state,#$05
.x ret

water:
 mov a,$fe
 beq .a
 call inject
.a mov a,$fd
 beq .x
 call snapshot
.x ret

; 64 radii x 2 channels, high bytes, faster than the write head
snapshot:
 mov a,!front
 beq .b
 jmp .c
.b
!i = 0
while !i < 64
 mov a,!ECHO+(!i*4+2)*4+1
 mov !SNAP+$80+!i,a
 mov a,!ECHO+(!i*4+2)*4+3
 mov !SNAP+$c0+!i,a
 !i #= !i+1
endwhile
 mov !front,#$80
 ret
.c
!i = 0
while !i < 64
 mov a,!ECHO+(!i*4+2)*4+1
 mov !SNAP+!i,a
 mov a,!ECHO+(!i*4+2)*4+3
 mov !SNAP+$40+!i,a
 !i #= !i+1
endwhile
 mov !front,#$00
 ret

; open water at the far end (cells 440-455 absorb), new splashes at the near end
inject:
 mov a,#$00
 mov x,#$40
.z mov !ECHO+440*4-1+x,a
 dec x
 bne .z
 mov a,!spL
 bne +
 jmp .r
+
 mov !spL,#$00
 incsrc ../build/injl.inc
.r mov a,!spR
 bne +
 jmp .x
+
 mov !spR,#$00
 incsrc ../build/injr.inc
.x ret

; --- 6: 128 heights to the CPU, three per handshake
stream:
 mov x,!front
 mov !cnt,#43
 mov !tok,#$81
.l mov a,!SNAP+0+x
 mov $f5,a
 mov a,!SNAP+1+x
 mov $f6,a
 mov a,!SNAP+2+x
 mov $f7,a
 inc x
 inc x
 inc x
 mov $f4,!tok
.w mov a,!tok
 cmp a,$f4
 beq .n
 mov a,$fd
 beq .w
 cmp !state,#$05
 bne .w
 call snapshot
 bra .w
.n inc !tok
 dbnz !cnt,.l
 mov !seq,#$ab
 jmp main

bit: db 1,2,4,8,16,32,64,128
edls: db 3,1,4
ends: db $f0,$e0,$f8
efbs: db $38,0,$48
evols: db $1c,0,$2c
eons: db $07,0,$e6
; instrument: sample, adsr1, adsr2, vol L, vol R
ins:
 db 0,$ff,$d1,$34,$34       ; 0 music box
 db 1,$ff,$f3,$26,$16       ; 1 pluck left
 db 1,$ff,$f3,$16,$26       ; 2 pluck right
 db 2,$fd,$ed,$34,$34       ; 3 bass
 db 3,$ff,$e0,$40,$40       ; 4 kick
 db 4,$ff,$e0,$14,$1c       ; 5 shaker
 db 5,$f9,$e0,$2e,$18       ; 6 slime ah
 db 6,$f8,$e0,$34,$34       ; 7 slime oh
 db 7,$f9,$e0,$14,$26       ; 8 slime ee
 db 8,$ff,$e0,$44,$08       ; 9 plop left
 db 8,$ff,$e0,$08,$44       ; 10 plop right
 db 9,$ff,$e0,$30,$08       ; 11 quack left
 db 9,$ff,$e0,$08,$30       ; 12 quack right
 db 10,$ff,$e0,$40,$40      ; 13 click
 db 11,$ff,$e0,$48,$48      ; 14 pop
 db 0,$ff,$b0,$20,$2c       ; 15 sparkle
 db 1,$ff,$f3,$18,$18       ; 16 pluck soft
 db 12,$ff,$f1,$17,$1d      ; 17 chip arpeggio
 db 13,$ff,$ce,$34,$2d      ; 18 lead
 db 14,$ff,$e0,$26,$2a      ; 19 clap
pitch: incbin ../build/pitch.bin
incsrc ../build/water.inc
assert pc() <= !SNAP
print "driver ends at ",pc
