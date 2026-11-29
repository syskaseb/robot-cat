"""Construct the shared pad/chin field and clip the renewed mask to the lower muzzle."""

import numpy as np
from scipy.ndimage import distance_transform_edt
import form,head_parts
from mesh_core import readmesh,export,box,clean
from pole import fields

from zszyj import weld


def build(ref,i2,work,i1_map):
    work.mkdir(exist_ok=True,parents=True)
    step=.85
    full,origin=form.create(ref,step)
    before,after,o=fields(ref,step)
    # Resample only the field difference onto the original 0.85 mm lattice.
    # The orbital dishes and all primary sagittal rails are carried by full.
    from scipy.ndimage import map_coordinates
    x=origin[0]+np.arange(full.shape[2])*step
    y=origin[1]+np.arange(full.shape[1])*step
    Y,X=np.meshgrid(y,x,indexing='ij')
    delta=after-before
    for i in range(full.shape[0]):
        z=origin[2]+i*step
        if o[2]+step<z<o[2]+step*(delta.shape[0]-2):
            pts=np.array([np.full_like(X,(z-o[2])/step),(Y-o[1])/step,(X-o[0])/step])
            full[i]+=map_coordinates(delta,pts,order=1,mode='constant')
    solid=form.level(full,origin,step,.72)
    grad=np.gradient(full,step)
    length=np.sqrt(sum(a*a for a in grad));del grad
    sdf=full/np.maximum(length,.12)
    sdf=np.where(full>0,np.minimum(sdf,distance_transform_edt(full>0)*step),sdf)
    cavity=form.level((sdf-2.85).astype('f'),origin,step,.74)
    # Keep the original fasteners and all cutouts, including the transverse key.
    skin=solid-cavity
    for name in ('Cam','ToF'):skin,_=head_parts.socket(solid,skin,name)
    skin,_,_=head_parts.nose(solid,skin)
    skin=skin.set_tolerance(.015).simplify(.025)
    m=skin.to_mesh()
    new=clean(i1_map(m.vert_properties[:,:3].astype(float)),m.tri_verts)
    roi=box([-326.,-107.,96.],[-226.,107.,166.8])
    # These trim planes keep the old removable shell joint and printed eye mounts.


    base=readmesh(i2)
    finished=(base-roi)+(new^roi)
    if len([s for s in finished.decompose() if s.volume()>.001])!=1:raise ValueError('Części odłączone')
    export(finished,work/'Maska.stl')
    weld(work/'Maska.stl')
