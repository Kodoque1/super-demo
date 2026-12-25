How gen/face_tiles.npz was made (not needed for a build):
1. fetch github.com/ICT-VGL/ICT-FaceKit and copy generic_neutral_mesh, identity000-009 and the expression meshes that prep.py names, with vertex_indices.json, to /tmp/ict/obj
2. gcc -O3 -march=native -ffast-math -shared -fPIC -o /tmp/ict/ras.so ras.c -lm
3. python3 load.py ; python3 prep.py
The person is invented: random weights (seed 107) on ten identity shapes; skin, hair, brows and eyes are painted by shade.py.

How gen/hair_heads.npz was made (not needed for a build): after steps 1 to 3, python3 hair_heads.py
A second invented person (seed 3 on the same ten shapes), in the 39 poses that gen/hair_model.py asks for. hair_shade.py and hair_facelib.py are the two files above, with eyes and lips made up for a smaller picture.
