from pathlib import Path
import sys
import FreeCAD as A,Mesh,numpy as np
def run(src,out):
    with np.load(src) as q:
        verts=[A.Vector(*p)for p in q['v'].tolist()];faces=list(map(tuple,q['f'].tolist()))
    d=A.newDocument('PanelI6');o=d.addObject('Mesh::Feature','Maska');o.Mesh=Mesh.Mesh((verts,faces))
    if not o.Mesh.isSolid() or o.Mesh.countComponents()!=1 or o.Mesh.hasNonManifolds():raise ValueError('Maska')
    d.recompute();d.saveAs(str(out.resolve()));A.closeDocument(d.Name)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
