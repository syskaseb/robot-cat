"""Compare FreeCAD's actual intersection segments in world coordinates after reopening."""
from pathlib import Path
import json,sys
import numpy as np,FreeCAD as A
def check(base,candidate,out):
    records={}
    for label,p in [('I3',base),('I4',candidate)]:
        doc=A.openDocument(str(p.resolve()));record={}
        for name in ('Maska','Oko_Cam','Oko_ToF'):
            mesh=doc.getObject(name).Mesh
            hits=mesh.getSelfIntersections()
            record[name]={'zamknieta':mesh.isSolid(),'skladowe':mesh.countComponents(),
                          'przeciecia_xyz':[[list(v) for v in row[2:]] for row in hits]}
        records[label]=record;A.closeDocument(doc.Name)
    src=np.array(records['I3']['Maska']['przeciecia_xyz']).mean(1)
    dst=np.array(records['I4']['Maska']['przeciecia_xyz']).mean(1)
    d=np.linalg.norm(dst[:,None]-src[None,:],axis=2).min(1)
    records['odleglosc_znalezisk_I4_od_I3_mm']=d.tolist()
    out.write_text(json.dumps(records,indent=2),encoding='utf8')
    print(len(src),len(dst),d.max(),flush=True)
if __name__=='__main__':check(*map(Path,sys.argv[1:4]))
