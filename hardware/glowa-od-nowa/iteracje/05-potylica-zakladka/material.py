"""Continuous inner support at the sliding flank. The land at the fixed collar is kept clear."""
import numpy as np
from scipy.interpolate import PchipInterpolator
def carry(v,f,q):
    from zakladka import ease
    x,y,z=v.T;side=abs(y)
    levels=[96.,108.,116.,123.,128.,135.,141.,149.,159.]
    radius=[38.,48.,56.,63.6,68.4,73.7,76.2,77.,78.]
    reference=PchipInterpolator(levels,radius)(np.clip(z,levels[0],levels[-1]))
    shape=ease(-194.,-173.,x)*(1-ease(-150.,-139.,x))*ease(103,118,z)*(1-ease(144,151,z))
    shape*=1-ease(-173,-155,x)*(1-ease(121.5,129,z))
    depth=reference-side
    q[:,1]-=np.sign(y)*1.6*ease(0,3.1,depth)*ease(39,56,side)*shape
    return q
