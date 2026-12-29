# IMPOSSIBLE
A demo for a stock Super Nintendo: 4 MB cartridge, no add-on chip. Twelve techniques in 59 seconds, then it starts again. It plays itself; the pad does nothing.

**It has run on a real Super Nintendo: [see the post by @Pcb_du_der](https://x.com/Pcb_du_der/status/2137426545551761568).** Greetings and a big thank you to Pcb_du_der for testing it!

| scene | what the console works out live | what was worked out beforehand | new pictures a second |
|---|---|---|---|
| Chrome balls | which floor square every reflected pixel sees, shadows, balls inside balls, bouncing | where each ball pixel's mirrored ray points | 60 |
| Marble head | brightness of 236 "ways of answering to a lamp" for two moving lamps | a path tracer rendered the head under 128 lamp positions; k-means learned the 236 answers and which one each pixel follows | 60 |
| Living face | eleven springs (nine expressions, turn and nod); the shift of 200 groups of skin summed from them; about 700 patches moved and drawn over each other | the head model, its painted skin and light, the cut into patches, the list of aims for the springs | 19 (lean 60) |
| Fire | sixteen whirls spin a 16 x 11 grid, a Poisson equation gives the flow, the flow carries whirls, flame, smoke and embers; the ball moves through it as a body, half of the gas goes round it. The ball's light: 73 dots of the living picture say how bright the fire is on every side, 105 patches of the ball take their share and mirror one dot each; it heats up and cools down | the colours of a flame by age, the ball's swing, how it is cut into patches, how a patch answers to light | 12 (ball, embers 60) |
| Sea | height and slope of the water at 120 x 36 points, what hides what, colour | two sheets of waves from a storm spectrum, colours of the sunset light, the sky | 9.6 (camera 60) |
| Long hair | 18 locks of five stiff pieces hang from the head, ten steps a second: every point flies on, every piece takes a new direction in one go and gets its length back; head, neck and shoulders keep the hair out. Seven more locks lie half way between two others. About 105 pieces sorted by depth, lit by the direction of the thread, painted as bands of dots | how the head moves (and so where the locks grow in every picture), 39 pictures of the head without its long hair, the pattern across a band, squares and light as tables | 10 |
| Wine | 11 upright slices of up to 11 water columns, 8 dots apart, 22 steps a second: the higher of two neighbours pushes wine into the lower one, inside every slice and from slice to slice. The hand's push and the tilt act on all of them. The surface over the 89 columns is lit and drawn from the far wall to the near one; up to 12 drops of spray fly in 3D | 24 pictures of the empty glass along the camera's path, the hand's movement, the shine for every slope, what one stream carries as a table of squares | 11 (glass 60) |
| Silk | a neural network (36-24-16) moves the cloth; its 16 numbers unfold into 13 x 13 points; light | training on 420 simulated drapes | 13 (ball 60) |
| Wrecking ball | 20 rigid blocks: place, turn, speeds, contacts with each other, the floor and the ball; filled outlines | tables of corners and contact forces | 10 (ball 60) |
| Man | a body of 13 weights, 12 sticks and 11 joints with muscles, 120 steps a second: gravity, floor, friction, three thrown balls. 30 times a second a learned controller reads 19 numbers (lean, height, speeds, joints, feet) and moves 8 joints. 15 lit limbs sorted by depth, a shadow from 15 of his points | the controller (training on this very arithmetic; motion capture as the example to follow), when and how the balls are thrown, colours across a limb | 16 (body, camera, floor, balls, shadow's place 60) |
| Stone head | about 3000 of 7900 splats turned, lit and drawn in depth order | the object, rebuilt from 67 photographs; splats fitted by rendering them exactly as the console does | 15 |
| Explosion | 128 bodies pushed, dragged, swirled and pulled home; 2071 pieces, each riding on two of them | colours and home places of the pieces | 20 |

What the captions do not say:
- The reflections in the chrome balls follow a true ray trace on 99.9 % of the floor pixels compared (not counting pixels on a line or inside the ball's own shadow). The balls reflect the floor, the sky and small versions of each other.
- The marble's light is precomputed light transport, combined live.
- The face's light and skin are painted beforehand and move with the skin; the expressions, the turn and the drawing are live. "Muscles" are the nine expression shapes: two lids, smile, jaw, brows, pursed lips, upper lip, and the eyes left-right and up-down.
- The fire is a coarse flow (whirls on a grid) that carries a fine picture. The ball mirrors the picture on the screen, not a room around it: near its rim what is right beside it, further in what is further away. Some tongues of flame are marked at the foot of the fire as burning in front of the ball; they add their light to it. The heat of the ball is one number, the same all over. It does not light the smoke.
- In the wine every column has one height and one speed to each neighbour (shallow water), so a wave cannot fold over. No wine gets lost between columns. The spray is on top of that: a drop starts where the wine shoots up the wall, with its speed, but takes no wine with it. Gravity is a quarter of what the glass's size would ask for, which makes it slow motion.
- The hair: 18 locks are simulated, seven are in-betweens and are left out at the back of the head. Every lock is one thread; the fine hairs are a pattern across it. Locks do not feel each other. The head is a ready-made picture for every pose, only the hair is live. The direction step follows the idea of Stable Cosserat Rods in a much simpler form: no twist, one pass from root to tip, bending as a pull towards the piece above.
- The blocks touch as pairs of circles, with true corners on the floor, so they can sink into each other a little.
- The splats are solid flat patches in depth order, not blended Gaussians. The curls of the stone head are lit a little deeper than they are.
- The man is simulated flat too, seen from the side; the drawing gives his limbs their depth. Nothing holds him up: without the controller he collapses. The controller is one small matrix for every thirtieth of a second, so it knows what comes next in its own routine (run, stop, backflip, stand) but not that balls will come. The throws were picked from random ones: hard, and survived. After the heavy ball his muscles are switched off. He runs the same way every time because the same numbers go in.

## Checked
snes9x and bsnes cores: no missed frame in the 60-a-second part of any scene over a full run, the same picture rates on both. Every place of the man in every frame compared, every depth and stream of the wine, every point of the hair, every dot of the hair's pictures and every colour of the ball in the fire are identical to the models on both cores. These checks were made on emulators; the test on a real console is Pcb_du_der's, linked at the top. The balls' uploads fill almost all of the vertical blank (line 259 of 262).

## Build
`tools/setup.sh` fetches and builds asar, the snes9x core and the windowless runner (needs git, gcc, g++, make, cmake; two minutes). Python packages: `pip install numpy scipy opencv-python-headless cairocffi`.

`./build.sh` needs python3 (numpy, scipy, opencv, cairocffi), gcc and asar (`ASAR=path/to/asar`). About a minute. `./build.sh asm` only reassembles. Training and modelling are separate: `cloth/`, `motion/`, `photogrammetry/`, `face/`; their results are in `gen/*.npz`.
The man, in order: `motion/mkref.py` (target motion; needs the BVH files 09_10 and 88_01 in `motion/data/009` and `088`), `es.py` (finds the push for the flip), `train.py` (needs jax), `pick.py`, `pick2.py` (throws, writes `gen/man_pol.npz`). `policy.npz` is the trained network; earlier rounds in floating point are not included.
`gen/wine_sim.c`, `gen/hair_sim.c`, `gen/man_sim.c` and the class `Ball` in `gen/fire_ball.py` compute exactly what the console computes.
The scan of the marble head is not included; without it the finished tables in `build/statue_*` are used.

## Try and check
- `./shots.sh 4 8 25 fire`: starts at a scene (4 is the fire, 7 the wine, 10 the man), takes 8 stills 25 frames apart, writes `fire.png`. It leaves a ROM that starts there; `./build.sh asm` brings the whole demo back.
- `python3 check.py tools/snes9x/libretro/snes9x_libretro.so 3700`: missed frames and new pictures a second, for every scene.
- `python3 check_rays.py`: the chrome balls against a ray trace. Needs the second core: `tools/setup.sh bsnes`.
- `python3 check_statue.py` needs the scan of the marble head.

## Credits
- Face: head model from ICT-FaceKit, USC Institute for Creative Technologies, MIT licence (`face/LICENSE-ICT-FaceKit.txt`). Both people, the talking one and the one with long hair, are invented.
- Marble head: "Igea" scan, Cyberware, from github.com/alecjacobson/common-3d-test-models (licence not stated there)
- Stone head: Buddha dataset, S. Gasparini, F. Castan, Y. Lanthony (2017), doi 10.5281/zenodo.1203283, CC BY 4.0
- Motion capture: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), BVH conversion by B. Hahne
- Ideas: Tessendorf 2001 (ocean spectra), Sloan et al. 2002 (precomputed radiance transfer), Holden et al. 2019 (subspace neural physics), Kerbl et al. 2023 (splats), Kajiya & Kay 1989 (hair light), Stam 1999 (moving a picture backwards along a flow), Kass & Miller 1990 (water as columns that push each other), Hsu et al. 2025 (Stable Cosserat Rods: directions in closed form), Bhokare et al. 2024 (hair made from a few bundles while it is drawn), Müller et al. 2007 and Macklin et al. 2016 (position-based dynamics), Xie, Karol & Hodgins 2026 (time-varying linear policies that stay smooth, arXiv 2602.18312)
