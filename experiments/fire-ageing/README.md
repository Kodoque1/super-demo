# A flame that ages by colour only
One frozen picture from the demo's fire scene, sent to the video chip once. After that the program only changes the colour list, and the flame burns out. Hold **B** to run time backwards.

Open `flame.sfc` in any Super Nintendo emulator.

| file | what it is |
|---|---|
| `flame.asm` | the whole program |
| `colours.asm` | the colour of a flame at every age |
| `picture.bin` | the frozen picture: every dot holds 128 minus its age |
| `make_data.py` | how the picture and the colours were taken out of the demo |
| `build.sh` | makes `flame.sfc`, needs [asar](https://github.com/RPGHacker/asar) 1.91 |

Checked in snes9x: video memory stays the same byte for byte while the flame burns, and the same clock value gives the same picture whether time runs forwards or backwards. Not tried on a real console.
