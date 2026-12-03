"""Two pad meridians and a continuous posterior mantle referenced to the pitch opening.
Coordinates in the neutral, assembled coordinate system (mm)."""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator,RectBivariateSpline
from scipy.ndimage import gaussian_filter,distance_transform_edt
from mesh_core import readmesh
import sys
def ease(t):
    t=np.clip(t,0.,1.);return t**3*(10+t*(-15+6*t))
def curve(stations,h):
    a,b=np.array(stations).T
    return PchipInterpolator(a,b)(np.clip(h,a[0],a[-1]))
def back_sheet(m):
    yy=np.arange(0.,84.);zz=np.arange(181.,268.)
    a=np.full((len(zz),len(yy)),np.nan)
    for i,z in enumerate(zz):
        for j,y in enumerate(yy):
            h=m.ray_cast([0,y,z],[-228,y,z])
            if h:a[i,j]=h[0].position[0]
    ind=distance_transform_edt(~np.isfinite(a),return_distances=False,return_indices=True)
    return RectBivariateSpline(zz,yy,gaussian_filter(a[tuple(ind)],(1.05,1.3)))
def pads(v):
    x,y,z=v.astype(float).T;s=np.abs(y)
    # Parallel meridians on the two pads. In any one horizontal slice their
    # axial retreat is shared all the way to the lower end of the nose seat.
    retreat=curve([(110,0),(118,-2.8),(126,-3.15),(134,-.9),(141,1.65),(148,3.2),
                   (154,3.45),(161,2.55),(168,.7),(174,0),(181,0)],z)
    skin=ease((-272-x)/19)*ease((69-s)/19)
    q=v.copy();q[:,0]=x+skin*retreat
    # Compress transverse pad coordinates beyond the nose footprint, returning
    # smoothly into the lateral cheek. There is no depth step beside the nose.
    compression=3.45*ease((s-11.9)/27)*ease((72-s)/25)*ease((z-126)/18)*ease((182-z)/17)
    q[:,1]=y-np.sign(y)*skin*compression
    return q
