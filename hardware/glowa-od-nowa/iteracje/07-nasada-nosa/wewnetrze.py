"""Support the inner wall according to paired normal thickness readings on the two sheets."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from mesh_core import M
from sciana import sample
from model import fade
def normals(v,f):
    out=np.zeros_like(v,dtype=float)
    tr=v[f];area=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])
    for j in range(3):np.add.at(out,f[:,j],area)
    return out/np.maximum(np.linalg.norm(out,axis=1)[:,None],1.e-12)
def carry(v,q,f,prev):
    import manifold3d as mf
    orig=M(mf.Mesh(v.astype('f'),f.astype('uint32')));new=M(mf.Mesh(q.astype('f'),f.astype('uint32')))
    n0=normals(v,f);n1=normals(q,f)
    x,y,z=v.T;depth=x-prev
    inner=(depth>1)&(depth<15)&(n0[:,0]>.14)&(n1[:,0]>.14)
    grid=np.zeros((19,40,4));iy=np.abs(y);iz=z-163
    for i in np.flatnonzero(inner&(iy<16)&(iz>2)&(iz<37)):
        a=sample(orig,v[i],n0[i]);b=sample(new,q[i],n1[i])
        if a is None or b is None:continue
        vec=n1[i]*max(0,min(a-b,1.6))
        vec[1]*=np.sign(y[i])
        grid[round(iy[i]),round(iz[i])]+=np.r_[vec,1]
    grid=gaussian_filter(grid,(1.5,1.9,0),mode='nearest')
    votes=grid[:,:,3];cols=[]
    for j in range(3):
        field=grid[:,:,j]/np.maximum(votes,.1)
        cols.append(map_coordinates(field,[iy,iz],order=1,mode='nearest'))
    delta=np.column_stack(cols);delta[:,1]*=np.sign(y)*fade(0,2,iy)
    w=(1-fade(12.8,15.5,iy))*fade(165.5,170,z)*(1-fade(194,199.5,z))
    w*=fade(.3,3.8,depth)*(1-fade(11,17,depth))
    return q+w[:,None]*delta
