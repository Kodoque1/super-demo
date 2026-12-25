import numpy as np, sys, os
D='/tmp/ict/obj/'
def verts(n): return np.array([l.split()[1:4] for l in open(D+n+'.obj') if l.startswith('v ')],float)
g=verts('generic_neutral_mesh'); F=[];UV=[];UF=[]
for l in open(D+'generic_neutral_mesh.obj'):
    if l.startswith('vt '): UV.append(l.split()[1:3])
    elif l.startswith('f '):
        p=[q.split('/') for q in l.split()[1:]]; i=[int(q[0])-1 for q in p]; u=[int(q[1])-1 for q in p]
        for k in range(1,len(i)-1): F.append((i[0],i[k],i[k+1])); UF.append((u[0],u[k],u[k+1]))
o=dict(g=g,F=np.array(F),UV=np.array(UV,float),UF=np.array(UF))
for f in sorted(os.listdir(D)):
    if f.endswith('.obj') and not f.startswith('generic'): o[f[:-4]]=(verts(f[:-4])-g).astype(np.float32)
np.savez_compressed('/tmp/ict/face.npz',**o); print({k:v.shape for k,v in o.items() if k in('g','F','UV','UF')},g.min(0),g.max(0))
for k in o:
    if o[k].shape==g.shape and k!='g': print(k,np.abs(o[k]).max().round(2),end='; ')
