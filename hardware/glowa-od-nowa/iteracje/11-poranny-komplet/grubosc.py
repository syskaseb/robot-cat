from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh
from poduszki import ORIGIN,NORMAL,TANGENT

def run(base,new):
    solids=[readmesh(p/'Maska.npz') for p in (base,new)]
    rows=[]
    for t in np.arange(-39,25,1.25):
        for y in np.arange(-39,40,1.5):
            c=ORIGIN+t*TANGENT+[0,y,0];col=[]
            for solid in solids:
                hits=solid.ray_cast(c+84*NORMAL,c-84*NORMAL)
                if not hits:break
                p=np.asarray(hits[0].position);n=np.asarray(hits[0].normal)
                if np.dot(n,NORMAL)<.15:break
                section=solid.ray_cast(p+.025*n,p-45*n)
                if len(section)<2:break
                col.append((np.linalg.norm(section[1].position-p),p))
            if len(col)==2 and np.linalg.norm(col[0][1]-col[1][1])>.10:
                rows.append([float(t),float(y),*[float(a[0]) for a in col],*col[1][1].tolist()])
    a=np.array(rows);return {'liczba':len(a),'minimum_I9_I11_mm':a[:,2:4].min(0).tolist(),'percentyl_5_I9_I11_mm':np.quantile(a[:,2:4],.05,axis=0).tolist(),'najtensza_t_y_I9_I11_XYZ':a[a[:,3].argmin()].tolist(),'mediana_mm':np.median(a[:,2:4],axis=0).tolist()}
if __name__=='__main__':
    a,b,out=map(Path,sys.argv[1:4]);r=run(a,b);out.write_text(json.dumps(r,indent=2));print(r)
