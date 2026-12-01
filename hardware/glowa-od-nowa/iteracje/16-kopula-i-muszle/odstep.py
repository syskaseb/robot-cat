"""Return the wall as a unit at the upper end of the fixed neck-collar sweep."""
from pathlib import Path
import numpy as np,sys
from loft import ease

def apply(folder):
    file=folder/'Potylica.npz'
    with np.load(file) as a:
        v,f=a['v'].copy(),a['f']
    x,y,z=v.astype(float).T
    # At maximum yaw/pitch the collar reaches Z=218.1 mm, between Y=1
    # and 21 mm. The mirrored zone also covers the other yaw direction.
    retreat=2.75*ease((z-211.8)/6.7)*ease((239.-z)/14.)
    retreat*=ease((x+180.)/23.)*ease((49.-abs(y))/15.)
    v[:,0]-=retreat.astype('f')
    np.savez_compressed(file,v=v,f=f)

if __name__=='__main__':apply(Path(sys.argv[1]))
