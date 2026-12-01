"""One terminal section carries the floor, both skins and the medial lip onto the fixed crown."""
from pathlib import Path
import numpy as np,sys
import loft,muszla
from geometria import ease
base=muszla.surfaces
def surfaces(x,y,z,od,ed):
    surface,dome,ear,cup=base(x,y,z,od,ed)
    if np.max(z)<239. or np.min(z)>272.:return surface,dome,ear,cup
    # Common section coordinates for the bowl and both sides of the actual
    # ear. There is no independent bead, cap or tool on the forehead.
    w=ease((37.-y)/13.)*ease((z-239.)/12.)*ease((272.-z)/7.)
    local_z=z-4.1*w
    oo,ee=loft.distances(np.broadcast_arrays(y,local_z)[0],np.broadcast_arrays(y,local_z)[1])
    # At the short foot the free edge and the open triangular floor turn
    # together. Reduce the flat land there by up to 1.15 mm in section.
    _,_,new,floor=base(x+8.*w,y,local_z,oo,ee+1.15*w)
    k=4.8-2.25*w
    blend=np.maximum(0.,k-np.abs(dome-new))
    return np.maximum(dome,new)+blend**2/(4*k),dome,new,floor
if __name__=='__main__':
    muszla.surfaces=surfaces;muszla.build(*map(Path,sys.argv[1:3]))
