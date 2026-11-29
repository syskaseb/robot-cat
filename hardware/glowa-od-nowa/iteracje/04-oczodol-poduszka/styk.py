"""Regularize the skinny transverse triangles at the I3 construction join before lofting."""
import numpy as np
from meshlib import mrmeshpy as mr, mrmeshnumpy as mn

def surface(v,f):
    m=mn.meshFromFacesVerts(np.ascontiguousarray(f,np.int32),np.ascontiguousarray(v,np.float32))
    faces=mn.getNumpyFaces(m.topology);points=mn.getNumpyVerts(m)
    tri=points[faces]
    x,y,z=tri.mean(1).T
    region=(abs(z-166.8)<2.3)&(x<-228)&(abs(y)<73)
    region&=~((x<-282)&(abs(y)<17))
    use=mr.FaceBitSet();use.resize(len(faces))
    for k in np.flatnonzero(region):use.set(mr.FaceId(int(k)))
    s=mr.DecimateSettings()
    s.region=use;s.maxError=.045;s.maxEdgeLen=3.2;s.tinyEdgeLength=.055
    s.touchBdVerts=False;s.packMesh=True
    mr.decimateMesh(m,s)
    return mn.getNumpyVerts(m).astype(float),mn.getNumpyFaces(m.topology).copy()
