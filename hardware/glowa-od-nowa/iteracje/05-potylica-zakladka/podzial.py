"""Conforming tessellation of the old lap before bending. Keep the mounting planes."""
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn

def prepare(v,f):
    m=mn.meshFromFacesVerts(np.ascontiguousarray(f,np.int32),np.ascontiguousarray(v,np.float32))
    def region():
        m.pack()
        tri=mn.getNumpyVerts(m)[mn.getNumpyFaces(m.topology)]
        lo=tri.min(1);hi=tri.max(1)
        active=(lo[:,0]<-121)&(hi[:,0]>-201.6)&(lo[:,2]<161)&(hi[:,2]>94)&((lo[:,1]<-35)|(hi[:,1]>35))
        use=mr.FaceBitSet();use.resize(len(tri))
        for i in np.flatnonzero(active):use.set(mr.FaceId(int(i)))
        return use
    use=region()
    s=mr.DecimateSettings();s.region=use;s.touchBdVerts=False;s.maxError=.022;s.maxEdgeLen=2.85;s.tinyEdgeLength=.025
    mr.decimateMesh(m,s)
    use=region()
    t=mr.SubdivideSettings();t.region=use;t.maxEdgeLen=1.75;t.maxEdgeSplits=130000
    t.maxDeviationAfterFlip=.008;t.maxAngleChangeAfterFlip=.08
    mr.subdivideMesh(m,t);m.pack()
    return mn.getNumpyVerts(m).astype(float),mn.getNumpyFaces(m.topology).copy()
