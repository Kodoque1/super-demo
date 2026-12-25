# obj -> flat binary, centred, scaled, turned a little
import sys,numpy as np
v=[];f=[]
for l in open(sys.argv[1]):
    if l[:2]=="v ": v.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=="f ": f.append([int(x.split("/")[0])-1 for x in l.split()[1:4]])
v=np.array(v); f=np.array(f,np.int32); v-=(v.max(0)+v.min(0))/2; v*=2.45/(v[:,1].max()-v[:,1].min()); a=np.radians(float(sys.argv[3])); c,s=np.cos(a),np.sin(a); v=v@np.array([[c,0,-s],[0,1,0],[s,0,c]]); v[:,1]+=float(sys.argv[4])
print(len(v),len(f),v.min(0),v.max(0)); open(sys.argv[2],"wb").write(np.array([len(v),len(f)],np.int32).tobytes()+v.astype(np.float32).tobytes()+f.tobytes())
