"""Confirm facet connectivity after float32 export. Remove only the measured
disconnected clipping fleck at the right lower rim, if it is still present."""
from pathlib import Path
import sys,json,numpy as np,trimesh
def run(folder,report):
    file=folder/'Kolnierz_staly.stl'
    shape=trimesh.load_mesh(file,process=True)
    chunks=shape.split(only_watertight=False)
    chunks=sorted(chunks,key=lambda s:-abs(s.volume))
    removed=[]
    for m in chunks[1:]:
        lo,hi=m.bounds
        if not (abs(m.volume)<.02 and np.all(lo>[-133.65,94.75,85.65]) and np.all(hi<[-132.45,95.8,88.45])):
            raise ValueError(('Dodatkowa rozłączna bryła',m.bounds,m.volume))
        removed.append(dict(trojkaty=len(m.faces),mm3=float(m.volume),granice=m.bounds.tolist()))
    if removed:chunks[0].export(file)
    actual=trimesh.load_mesh(file,process=True);cc=actual.split(only_watertight=False)
    if len(cc)!=1 or not actual.is_watertight or not actual.is_winding_consistent:raise ValueError(file)
    report.write_text(json.dumps(dict(skladowe_po_zapisie=len(cc),usuniete=removed,trojkaty=len(actual.faces)),indent=2),encoding='utf8')
    print('Kolnierz, skladowe po zapisie',len(cc),'odpryski',removed,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))

