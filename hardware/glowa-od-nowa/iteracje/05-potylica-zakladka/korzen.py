"""Read the material shared by the returning flank and the old yaw sleeve at their root."""
from pathlib import Path
import json,sys,numpy as np
from mesh_core import readmesh
from powrot import liner
def run(base,out):
    old=readmesh(base/'Oslona_Yaw.npz');added=liner()
    root=old^added;rows=[]
    for z in np.linspace(111.5,158.9,151):
        hs=root.ray_cast([-152.85,-88,z],[-152.85,-30,z])
        yy=sorted(h.position[1] for h in hs)
        widths=[b-a for a,b in zip(yy[::2],yy[1::2])]
        rows.append([round(float(z),4),round(sum(widths),4)])
    if min(w for _,w in rows)<=0:raise ValueError(rows)
    out.write_text(json.dumps({'X_mm':-152.85,'wspolny_material_mm3':root.volume(),'Z_i_wspolne_Y_mm':rows},indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
