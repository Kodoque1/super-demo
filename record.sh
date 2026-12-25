#!/bin/sh
# records the untouched ROM (snes9x core, untouched palette) to impossible.mp4, 5x pixels, 60 fps
set -e; cd "$(dirname "$0")"; A=${A:-44}; B=${B:-716}; P=/tmp/cap.rgb; rm -f $P; mkfifo $P
tools/run tools/snes9x/libretro/snes9x_libretro.so impossible.sfc $((B+2)) -a /tmp/cap.wav -v $P 2>/dev/null &
ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 256x224 -framerate 60 -i $P -vf "trim=start_frame=$A:end_frame=$B,setpts=PTS-STARTPTS,scale=1280:1120:flags=neighbor,scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv" -c:v libx264 -preset fast -crf 23 -colorspace bt709 -color_primaries bt709 -color_trc bt709 /tmp/v.mp4
wait
ffmpeg -loglevel error -y -i /tmp/v.mp4 -ss $(python3 -c "print($A/60.0988)") -i /tmp/cap.wav -af "atempo=0.998356,volume=1.2,aresample=48000,alimiter=limit=0.89:level=false" -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart impossible.mp4
