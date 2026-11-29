"""Convex distance certificate for a triangle near an edge of a projected patch."""
import numpy as np
from trimesh.triangles import closest_point
def certify(tri,targets,tol=.035,level=0):
    if not len(targets):raise ValueError('Empty neighborhood')
    dist=np.stack([np.linalg.norm(closest_point(targets,np.repeat(p[None,:],len(targets),axis=0))-p,axis=1) for p in tri])
    b=float(np.min(dist.max(0)))
    if b<=tol:return b
    if dist.min(1).max()>tol or level>=15:raise ValueError(('distance',dist.min(1).max(),tri.mean(0)))
    i,j,k=tri;a=(i+j)/2;c=(k+i)/2;d=(k+j)/2
    return max(certify(t,targets,tol,level+1) for t in (np.array([i,a,c]),np.array([a,j,d]),np.array([c,d,k]),np.array([a,d,c])))
