"""Read only the two real sensor stacks and their screws from the selected assembly."""
from pathlib import Path
import sys
import numpy as np
import FreeCAD as A
def extract(model,out):
    out.mkdir(exist_ok=True,parents=True);d=A.openDocument(str(model.resolve()))
    for o in d.Optyka.Group:
        if not (o.Name in ('D21_ToF','D21_Camera_OEM') or o.Name.startswith(('D21_TOF_primary_','D21_CAM_primary_'))):continue
        if o.Name=='D21_Camera_OEM':
            vs=[];ns=[]
            for s in o.Shape.Solids:
                v,_=s.tessellate(.06)
                if v:vs.extend(tuple(p) for p in v);ns.append(len(v))
            np.savez(out/(o.Name+'.npz'),v=np.array(vs),counts=np.array(ns))
        else:
            v,f=o.Mesh.Topology if 'Mesh' in o.PropertiesList else o.Shape.tessellate(.12)
            np.savez(out/(o.Name+'.npz'),v=np.array([tuple(p) for p in v]),f=np.array(f))
    A.closeDocument(d.Name)
if __name__=='__main__':extract(*map(Path,sys.argv[1:3]))
