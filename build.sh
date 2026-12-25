#!/bin/sh
# art + sound + music + tables -> build/, then assemble. Needs python3 (numpy, scipy, opencv, cairocffi), gcc and asar.
set -e
cd "$(dirname "$0")"; A=${ASAR:-tools/asar/build/asar/bin/asar}; case $A in /*) ;; *) A=$PWD/$A;; esac
if [ "$1" != asm ]; then (cd gen && python3 audio.py && python3 seq.py && python3 water.py && python3 balls.py && ./statue.sh && python3 ocean.py && python3 head.py && python3 silk.py && python3 man.py && python3 blast.py && python3 wine.py && python3 wall.py && python3 fire.py && python3 hair.py && python3 face.py); fi
python3 gen/widths.py
cd src; rm -f ../build/driver.bin ../impossible.sfc
$A driver.asm ../build/driver.bin
python3 ../gen/longbranch.py $A --fix-checksum=on -Dstart=${START:-0} main_w.asm ../impossible.sfc
