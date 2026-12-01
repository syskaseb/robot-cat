"""Compare the actual mask and cap material in the conservative rectangular ray bundle."""
from pathlib import Path
import numpy as np,json
from head_parts import eye_coordinate,local_field,transform
from mesh_core import readmesh
import sys
def run(folders,out):
    result={}
    for eye in ('Cam','ToF'):
        b,o,_=eye_coordinate(eye);field=transform(local_field(eye),b,o);records={}
        for n in ('Maska','Nos'):
            reference=None;previous=None;rows=[]
            for p in folders:
                part=readmesh(p/(n+'.npz'))
                sect=part^field;vol=max(0.,sect.volume())
                if reference is None:reference=sect
                extra=max(0.,(sect-reference).volume()) if vol>0 else 0.
                prevadd=max(0.,(sect-previous).volume()) if previous is not None and vol else 0.
                rows.append(dict(mm3=vol,nowy_material_wzgledem_U3_mm3=extra,nowy_material_wzgledem_poprzedniej_mm3=prevadd))
                previous=sect
            records[n]=rows
        result[eye]=records
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)
if __name__=='__main__':run([Path(p) for p in sys.argv[1:4]],Path(sys.argv[4]))
