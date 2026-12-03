import numpy as np
from luki import ease,curve,pads
from skron import temples
from obwod import B

def foundation(v):
    x,y,z=v.astype(float).T;s=np.abs(y)
    q=pads(v)
    nose=(1-ease((s-11.9)/8))*(1-ease((z-173.)/8))*ease((z-151.)/3)
    q=v+(q-v)*(1-nose*(1-ease((-293-x)/8)))[:,None]
    q[:,2]+=(q[:,0]-x)*B[2,0]/B[0,0]
    return temples(q)
