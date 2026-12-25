import numpy as np
def hue15(c):    # the 5-bit colour whose hue stays closest, so dark steps do not turn pink or green
    f=np.floor(c); best=None
    for k in range(27):
        v=np.clip(f+np.array([k%3,k//3%3,k//9])-1,0,31); e=v-c; l=(e*[.35,.5,.15]).sum(); h=e-l; s_=c.sum()+4; q=(e**2).sum()*.35+30*l*l/s_*3+12*(h**2).sum()/s_*3
        if best is None or q<best[0]: best=(q,v)
    return best[1].astype(int)
