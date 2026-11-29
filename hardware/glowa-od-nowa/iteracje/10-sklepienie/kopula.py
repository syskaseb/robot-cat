"""Two longitudinal tangent-arc guides and one symmetric transverse interpolation.
Dimensions are in world millimetres, with positive X pointing towards the nape.
"""
import numpy as np
from model import guide,fade
# (Z, delta X, dX/dZ). The axis passes the high central cap of the stationary collar.
MERIDIAN=((207.,0.,0.),(216.,1.5,.22),(226.,4.1,.33),
          (240.,9.0,.22),(246.,9.0,-.22),(260.,0.,0.))
# The wide lateral sections turn over the posterior cheek and into the free ear.
FLANK=((206.,0.,0.),(215.,2.1,.36),(226.,5.3,.16),
       (234.,5.9,0.),(241.,4.0,-.50),(250.,0.,0.))
def reshape(vertices):
    q=vertices.copy()
    x,y,z=vertices.T
    lateral=fade(14.,56.,abs(y))
    dx=guide(z,MERIDIAN)*(1.-lateral)+guide(z,FLANK)*lateral
    # This common transverse section leaves the ear bases at the split and
    # the full free pinnae at their datums. The roll-in is outside the bearing.
    q[:,0]+=dx*fade(-184.,-144.,x)*(1.-fade(66.,83.,abs(y)))
    return q
