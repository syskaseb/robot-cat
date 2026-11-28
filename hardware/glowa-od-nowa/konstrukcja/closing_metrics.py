from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh
from head_parts import transform
from neck_fit import joint
from cable import sample,band
def run(parts,out):
    x,w,n,_=sample(-20,5);R,t=joint(-20,5)
    c=transform(band(x,w,n),R.T,-R.T@t)
    roof=readmesh(parts/'Potylica.stl')
    result=dict(yaw=-20,pitch=5,szerokosc_obwiedni_tasmy_mm=16.8,grubosc_obwiedni_mm=1.8,
                przeciecie_mm3=float((roof^c).volume()),odstep_od_obwiedni_mm=float(roof.min_gap(c,3.)))
    (out/'csi-przy-dachu.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))

