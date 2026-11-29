"""Construction frame for each cheek, millimetres in the assembly."""
from pathlib import Path
import numpy as np
from scipy.interpolate import RectBivariateSpline
from pomiar import solid
C=np.array([-283.,33.,0.])
N=np.array([-.8,.6,0.])
U=np.array([.6,.8,0.])
def table(mesh,us,zs):
    data=np.empty((len(us),len(zs)))
    for i,u in enumerate(us):
        for j,z in enumerate(zs):
            p=C+u*U+[0.,0.,z]
            hits=mesh.ray_cast(p+42*N,p-65*N)
            data[i,j]=(np.asarray(hits[0].position)-p)@N if hits else np.nan
    return data
