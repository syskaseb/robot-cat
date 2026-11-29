"""Three tangent arcs with one turn direction along the median nasal bridge."""
from math import atan,tan,radians
from scipy.optimize import brentq
from arc_design import tangent_arc,unit
import numpy as np
def nose_rail(z0,x0,s0,z1,x1,s1):
    # The short end transitions each meet the shallow central arc tangentially.
    dz=np.array([4.,z1-z0-11.,7.])
    a,b=atan(s0),atan(s1)
    arc_turn=np.sign(a-b)*min(radians(6),abs(a-b)/3)
    def directions(m):return np.array([a,m+arc_turn/2,m-arc_turn/2,b])
    def rises(m):
        t=directions(m)
        return dz*np.tan((t[:-1]+t[1:])/2)
    m=brentq(lambda t:rises(t).sum()-(x1-x0),-.9,1.1)
    ang=directions(m)
    p=np.array([z0,x0]);edges=[]
    for h,k,t in zip(dz,rises(m),ang):
        q=p+[h,k];edges.append(tangent_arc(p,unit([1,tan(t)]),q));p=q
    return edges
