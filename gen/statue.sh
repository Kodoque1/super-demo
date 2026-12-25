#!/bin/sh
# the marble head: path trace once (about a minute), then learn the 236 answers. the scan itself is not in this package (see README): without it the finished tables in build/ are used
set -e; M=${MODEL:-/tmp/models/m/data/igea.obj}
[ -f "$M" ] || [ -f statue.bin ] || { echo "statue: no scan, using build/statue_*"; exit 0; }
gcc -O3 -march=native -ffast-math statue.c -o /tmp/statue -lm -lpthread
[ -f statue.bin ] || python3 mesh.py "$M" statue.bin 24 0
[ /tmp/statue.f32 -nt statue.c ] || /tmp/statue statue.bin /tmp/statue.f32 /tmp/statue_mask.u8
python3 statue.py
