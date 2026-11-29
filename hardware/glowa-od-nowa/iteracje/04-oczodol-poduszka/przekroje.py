from pathlib import Path
import sys,json
import numpy as np
from mesh_core import readmesh

def measure(before,after,out):
    ref=readmesh(before/'Maska.npz');end=readmesh(after/'Maska.npz');rows=[]
    for y,z in [(10,171),(14,169),(20,165),(28,163),(39,160),(50,162),(60,165),(22,134),(39,141)]:
        for side in (-1,1):
            yy=y*side
            a=[m.ray_cast([-335,yy,z],[-205,yy,z])[0] for m in (ref,end)]
            rows.append(dict(Y=yy,Z=z,X_I3=round(a[0].position[0],3),X_I4=round(a[1].position[0],3),
                             wysuniecie_mm=round(a[0].position[0]-a[1].position[0],3),
                             kat_normalnych_deg=round(float(np.rad2deg(np.arccos(np.clip(np.dot(a[0].normal,a[1].normal),-1,1)))),2)))
    out.write_text(json.dumps(rows,indent=2));print(rows[::2])
if __name__=='__main__':measure(*map(Path,sys.argv[1:4]))
