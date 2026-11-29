from pathlib import Path
from functools import lru_cache
import sys,numpy as np
@lru_cache(maxsize=1)
def ear_surface():
    import head_profiles
    sys.path.insert(0,str(Path(head_profiles.__file__).resolve().parents[1]/'iteracje/02-uszy'))
    from nowe_uszy import ear_field
    return ear_field
def clearance(x,y,z):
    # Rows at quarter-millimetre spacing evaluate the dimensioned I2 pinna.
    # Positive distance is outside its envelope.
    field=ear_surface();a=np.floor(z*4)/4;result=np.full(len(z),50.)
    for h in np.unique(a[(z>=209)&(z<247)]):
        ix=a==h;t=(z[ix]-h)*4
        result[ix]=-((1-t)*field(x[ix],y[ix],float(h))+t*field(x[ix],y[ix],float(h+.25)))
    return result
