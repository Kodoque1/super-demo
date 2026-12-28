#!/bin/sh
# Assembles flame.sfc. Needs asar 1.91 (https://github.com/RPGHacker/asar): ASAR=path/to/asar ./build.sh
set -e
cd "$(dirname "$0")"
"${ASAR:-asar}" --fix-checksum=on flame.asm flame.sfc
