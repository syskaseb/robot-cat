from pathlib import Path
import json,sys,numpy as np
from mesh_core import readmesh
from head_profiles import EZ,SF
def profile(file):
    ear=readmesh(file);rows=[]
    for row in (7,9,12,14,16):
        z=EZ+(39-row)*SF
        for side in (-1,1):
            section=ear.slice(z).to_polygons()
            s=np.vstack([p for p in section if np.mean(p[:,1])*side>0])
            lo,hi=np.min(s[:,1]*side),np.max(s[:,1]*side)
            # Rim ends of the tactile bowl: a chord in an actual horizontal
            # slice. Positive setback means the concha is further back.
            xs=[]
            for u in (-.68,0,.68):
                y=(lo+hi+(hi-lo)*u)*.5*side
                h=ear.ray_cast([-353,y,z],[-80.,y,z])
                xs.append(float(h[0].position[0]))
            rows.append(dict(wiersz_v=row,Z_mm=z,strona=side,wewn_mm=float(lo),zewn_mm=float(hi),wewn_px=float(lo/SF),zewn_px=float(hi/SF),wnetrze_za_cieciwa_mm=xs[1]-(xs[0]+xs[2])/2))
    return rows
def run(file,out):
    rows=profile(file);out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
    print([(r['wiersz_v'],round(r['wewn_px'],2),round(r['zewn_px'],2),round(r['wnetrze_za_cieciwa_mm'],2)) for r in rows if r['strona']==1])
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))

