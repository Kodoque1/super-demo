"""Takes one frozen fire picture and the fire's colours out of the demo.

usage: make_data.py ram.bin ../../impossible.sfc

ram.bin is the console's 128 KB of work memory, saved by an emulator during the
fire scene. Writes picture.bin (what goes to video memory) and colours.asm.
Both are already in this folder; this is only here to show where they came from.
"""
import sys

W = 128
ram = open(sys.argv[1], "rb").read()
rom = open(sys.argv[2], "rb").read()
now = ram[0x74]                                     # the demo's flame clock
shown = ram[0x78] | ram[0x79] << 8                  # the picture that was finished last
dots = ram[0x10000 + shown:][:W * W]


def number(dot):
    """The demo stores when a dot was lit. Store 128 - age, so the clock can start at 0."""
    lit = dot & 127                                 # the top bit only means "in front of the ball"
    age = (now - lit) & 127
    return 0 if lit == 0 or age >= 64 else 128 - max(age, 1)


# rows 88 and below are scratch space of the demo
nums = [number(d) if i < 88 * W else 0 for i, d in enumerate(dots)]
vram = bytearray(32768)
for ty in range(16):                                # even bytes: which tile goes where
    for tx in range(16):
        vram[(ty * 128 + tx) * 2] = ty * 16 + tx
for y in range(W):                                  # odd bytes: the dots, tile by tile
    for x in range(W):
        tile = y // 8 * 16 + x // 8
        vram[(tile * 64 + y % 8 * 8 + x % 8) * 2 + 1] = nums[y * W + x]
open("picture.bin", "wb").write(vram)

# the demo's colour for every age 0-127, found by its first colours
at = rom.index(bytes.fromhex("ff6bdf63df5b"))
ramp = [rom[at + 2 * a] | rom[at + 2 * a + 1] << 8 for a in range(128)]
smoke_gone = ramp[127]
with open("colours.asm", "w") as f:
    f.write("; The life of a flame as a strip of colours, oldest first. The youngest is at the end.\n"
            "; A colour is $0000-$7fff: blue * 1024 + green * 32 + red, each 0-31.\n"
            "Strip:\n"
            f" fillword ${smoke_gone:04x} : fill 192*2   ; ages 255 to 64: burnt out, the background\n")
    for age in range(63, -1, -1):
        c = ramp[age]
        f.write(f" dw ${c:04x}   ; age {age:2}   red {c & 31:2} green {c >> 5 & 31:2} blue {c >> 10:2}\n")
