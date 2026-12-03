"""Tessellate the actual supplier shapes at their reopened assembly placements."""
from pathlib import Path
import FreeCAD as A,numpy as np,sys
def export(path,out):
    out.mkdir(exist_ok=True,parents=True);doc=A.openDocument(str(path.resolve()))
    for o in doc.getObject('Optyka').Group:
        n=o.Name
        if n not in ('D21_ToF','D21_Camera_OEM') and not n.startswith(('D21_CAM_primary_','D21_TOF_primary_')):continue
        vs=[];fs=[];counts=[];offset=0
        for solid in o.Shape.Solids:
            v,f=solid.tessellate(.065);a=np.array([tuple(p) for p in v],dtype='f')
            if not len(a):continue
            vs.append(a);fs.append(np.array(f,dtype='i')+offset);offset+=len(a);counts.append(len(a))
        np.savez_compressed(out/(n+'.npz'),v=np.vstack(vs),f=np.vstack(fs),counts=np.array(counts))
        print(n,len(counts),flush=True)
    A.closeDocument(doc.Name)
if __name__=='__main__':export(*map(Path,sys.argv[1:3]))
