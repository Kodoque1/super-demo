#!/bin/sh
# setup.sh [bsnes] : fetch and build what the build and the checks need, in tools/. needs git, gcc, g++, make, cmake; python packages: see README
# asar assembles the ROM, snes9x and tools/run play it without a window. with "bsnes" also the second emulator core (check_rays.py, check.py). safe to run again
set -e; cd "$(dirname "$0")"; J=$(nproc 2>/dev/null || echo 2)
get(){ # folder, repository, commit
    [ "$(git -C "$1" rev-parse HEAD 2>/dev/null)" = "$3" ] && [ -e "$1/.git" ] && return
    [ ! -e "$1" ] || { echo "tools/$1 exists but is not at $3: move it away first"; exit 1; }
    git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD; }
get asar https://github.com/RPGHacker/asar 6a6dbdaed8cb773e583052ce4f66375bd896c3a1            # v1.91
get snes9x https://github.com/libretro/snes9x af870e0e46e02c64818d02db221040cc06d4aafc
get bsnes-libretro https://github.com/libretro/bsnes-libretro f9344df74b3a6de49996cd4841038443ef595502      # run.c needs its libretro.h in any case
cmake -S asar/src -B asar/build -DCMAKE_BUILD_TYPE=Release; cmake --build asar/build -j"$J"
make -C snes9x/libretro -j"$J"
gcc -O2 run.c -o run -ldl
if [ "$1" = bsnes ]; then
    # this core does not hand out the console's memory; run.c needs it
    L=bsnes-libretro/bsnes/target-libretro/libretro.cpp; C=bsnes-libretro/bsnes/sfc/cpu/cpu.cpp
    grep -q wramPtr $C || printf '\nvoid* wramPtr() { return SuperFamicom::cpu.wram; }\n' >> $C
    grep -q wramPtr $L || sed -i -e '/^void \*retro_get_memory_data/,/^}/s/^\treturn nullptr;/\treturn id == RETRO_MEMORY_SYSTEM_RAM ? wramPtr() : nullptr;/' -e 's/^void \*retro_get_memory_data(unsigned id)$/extern void* wramPtr();\n&/' $L
    make -C bsnes-libretro -j"$J" target=libretro binary=library platform=unix local=false
fi
echo "ready: tools/asar, tools/snes9x, tools/run${1:+, tools/bsnes-libretro}"
