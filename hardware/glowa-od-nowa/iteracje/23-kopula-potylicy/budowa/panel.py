import numpy as np
from mesh_core import M
import manifold3d as mf

def ease(t):
    t=np.clip(t,0.,1.)
    return t**3*(10+t*(-15+6*t))

def slab(y,z,left,right):
    Y,Z=np.meshgrid(y,z,indexing='ij')
    a=np.stack(np.broadcast_arrays(left,Y,Z),axis=-1).reshape(-1,3)
    b=a.copy();b[:,0]=np.broadcast_to(right,Y.shape).ravel()
    ids=np.arange(len(a)).reshape(Y.shape)
    i,j,k,l=ids[:-1,:-1].ravel(),ids[1:,:-1].ravel(),ids[1:,1:].ravel(),ids[:-1,1:].ravel()
    f=np.vstack((np.c_[i,j,k],np.c_[i,k,l]))
    edge=np.r_[ids[:-1,0],ids[-1,:-1],ids[:0:-1,-1],ids[0,:0:-1]]
    n=len(a);h=np.roll(edge,-1)
    fs=np.vstack((f[:,::-1],f+n,np.c_[edge,h,h+n],np.c_[edge,h+n,edge+n]))
    return M(mf.Mesh64(np.vstack((a,b)),fs.astype('uint64')))
