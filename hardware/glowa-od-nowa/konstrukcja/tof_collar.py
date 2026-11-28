"""Use actual four jacket centrelines only in the reported aft collar conflict."""
from pathlib import Path
import json,sys,numpy as np
from mesh_core import readmesh
from tof_route import tube
def run(parts,reference,out):
    collar=readmesh(parts/'Kolnierz_staly.stl');source=json.loads(reference.read_text(encoding='utf8'));rows=[]
    for p in source['pozy']:
        for i,points in enumerate(p['zyly']):
            if len(points)<2:continue
            jacket=tube(np.asarray(points),1.05,32)
            c=(jacket^collar)
            rows.append(dict(yaw=p['yaw'],pitch=p['pitch'],EXT=11+i,przeciecie_mm3=c.volume(),granice=np.round(c.bounding_box(),2).tolist() if c.volume()>.001 else None,odstep_mm=float(jacket.min_gap(collar,5.))))
    out.write_text(json.dumps(rows,indent=2),encoding='utf8')
    print('actual aft jackets',[(a['EXT'],a['yaw'],a['pitch'],round(a['przeciecie_mm3'],2)) for a in rows if a['przeciecie_mm3']>.01],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))

