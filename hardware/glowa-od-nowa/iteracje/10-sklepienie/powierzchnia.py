"""Retriangulate the exposed rear quadrant before bending it and split the paint contour."""
from pathlib import Path
import sys,numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from wykonczenie import level
from triangulacja import clean
from podzial import split

def rear_tris(v,f):
    t=v[f];c=t.mean(1);x,y,z=c.T
    a=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    # Both dorsal surfaces must resolve the same bend, including long inner triangles. Keep the original
    # perimeter at the edge of the regional retessellation.
    active=(x>-177.)&(z>207.8)&(z<253.)&(abs(y)<82.)&(a[:,0]>0.)
    region=mr.FaceBitSet(len(f))
    for i in np.flatnonzero(active):region.set(mr.FaceId(int(i)))
    mesh=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
    flips=mr.DeloneSettings()
    flips.region=region;flips.maxDeviationAfterFlip=.015;flips.maxAngleChange=.13
    mr.makeDeloneEdgeFlips(mesh,flips,4)
    cfg=mr.SubdivideSettings()
    cfg.region=region;cfg.maxEdgeLen=2.;cfg.maxEdgeSplits=30000
    cfg.maxAngleChangeAfterFlip=.13;cfg.maxDeviationAfterFlip=.012
    cfg.smoothMode=False;cfg.projectOnOriginalMesh=False;cfg.subdivideBorder=False
    mr.subdivideMesh(mesh,cfg)
    return mn.getNumpyVerts(mesh).astype(float),mn.getNumpyFaces(mesh.topology).copy()

def finish(v,f,name):
    score=level(v)
    score[abs(score)<.0001]=0.
    if ((score[f].min(1)<0)&(score[f].max(1)>0)).any():v,f=split(v,f,score)
    v=v.astype('f');f=f.astype('i')
    if name=='Maska':v,f=clean(v,f)
    return v,f
