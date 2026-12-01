from meshlib import mrmeshpy as mr, mrmeshnumpy as mn

def pairs(v,f):
    mesh=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
    return [[int(h.aFace),int(h.bFace)] for h in mr.findSelfCollidingTriangles(mesh)]
