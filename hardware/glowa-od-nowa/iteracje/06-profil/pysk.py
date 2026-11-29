"""A single rostral pose for nose, seat and brow, blending into the fixed optical belt."""
import numpy as np
from scipy.spatial.transform import Rotation
PIVOT=np.array([-300.,0.,157.5])
ANGLE=-7.5
R=Rotation.from_euler('y',ANGLE,degrees=True).as_matrix()
MOVE=np.array([-1.55,0.,-1.8])
def rigid(v):return (v-PIVOT)@R.T+PIVOT+MOVE
def bend(n,v):
    from model import fade
    if n in ('Nos','Rygiel_nosa'):return rigid(v)
    x,y,z=v.T;wide=np.abs(y)
    # Tangent rails bound the rigid rostrum at the real rear pin and at the
    # eye carrier. The full lip and both sides of the nose receive one pose.
    deep=(1-fade(10.,35.,wide))*(1-fade(163.,178.,z))
    end=-260.9+31.5*deep
    start=end-(12.5+8.5*deep+3.0*fade(12.,50.,wide))
    front=1-fade(start,end,x)
    apex=fade(116.,142.,z)*(1-fade(193.,234.,z))
    w=front*apex*(1-fade(28,85,wide))
    return v+w[:,None]*(rigid(v)-v)
