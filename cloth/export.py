import numpy as np
n=np.load('/tmp/net.npz'); z=np.load('/tmp/pca.npz'); K=int(n['K']); X=np.load('/tmp/X.npy',mmap_mode='r'); Z=((np.array(X[5,:6]).reshape(6,-1)-z['m'])@z['V'][:,:K])/n['sg']; np.savez_compressed('../gen/silk_net.npz',m=z['m'],V=z['V'][:,:K],sg=n['sg'],r=n['r'],a=n['a'],b=n['b'],c=n['c'],d=n['d'],K=K,z0=Z[3],z1=Z[4])
