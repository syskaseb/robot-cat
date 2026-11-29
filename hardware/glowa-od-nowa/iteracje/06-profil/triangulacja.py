"""Retriangulate only intersecting facet stars of the deformed mask; retain their perimeter."""
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def clean(v,f):
    surface=mn.meshFromFacesVerts(np.asarray(f,np.int32),np.asarray(v,np.float32))
    hits=mr.findSelfCollidingTriangles(surface)
    if not len(hits):return v,f
    region=mr.FaceBitSet(len(f))
    for pair in hits:
        region.set(pair.aFace);region.set(pair.bFace)
    mr.expand(surface.topology,region,2)
    cfg=mr.DecimateSettings();cfg.region=region;cfg.maxError=.008;cfg.maxBdShift=0
    cfg.touchBdVerts=False;cfg.optimizeVertexPos=False;cfg.packMesh=True
    mr.decimateMesh(surface,cfg)
    residual=mr.findSelfCollidingTriangles(surface)
    if len(residual):raise ValueError(('Pozostałe pary ścian',len(residual)))
    return mn.getNumpyVerts(surface).copy(),mn.getNumpyFaces(surface.topology).copy()
if __name__=='__main__':
    import sys
    d=np.load(sys.argv[1]);v,f=clean(d['v'],d['f']);np.savez_compressed(sys.argv[2],v=v,f=f);print(v.shape,f.shape)
