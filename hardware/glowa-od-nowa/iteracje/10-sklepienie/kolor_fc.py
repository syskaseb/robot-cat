"""Reopen the actual changed objects and read the linked facet colours from FreeCAD."""
import sys,numpy as np,FreeCAD as A
from pathlib import Path
src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True)
d=A.openDocument(str(src.resolve()))
for n in ('Maska','Potylica'):
    o=d.getObject(n);v,f=o.Mesh.Topology
    c=np.rint(np.asarray(o.Wykonczenie)[:,:3]*255).astype('uint8')
    assert len(c)==len(f) and len(np.unique(c,axis=0))==2
    np.savez_compressed(out/(n+'.npz'),v=np.array([tuple(p) for p in v],dtype='f'),f=np.asarray(f,dtype='i'),c=c)
A.closeDocument(d.Name)
