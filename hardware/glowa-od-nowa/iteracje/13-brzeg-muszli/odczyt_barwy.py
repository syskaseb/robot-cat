"""Read both face finishes through FreeCAD. Geometry arrays are exported by readback.py."""
import sys
from pathlib import Path
import numpy as np, FreeCAD as App
model,out=map(Path,sys.argv[1:3])
d=App.openDocument(str(model.resolve()))
for name in ('Potylica','Maska'):
    obj=d.getObject(name)
    rgb=np.rint(np.asarray(obj.Wykonczenie)[:,:3]*255).astype(np.uint8)
    assert len(rgb)==obj.Mesh.CountFacets
    np.savez_compressed(out/(name+'-barwy.npz'),rgb=rgb)
App.closeDocument(d.Name)
