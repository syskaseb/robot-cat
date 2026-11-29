"""Paired normal chords on the changed cheeks and beside the mounting lip."""
from pathlib import Path
import sys,json
import numpy as np
from stok import TO_LOCAL
from mesh_core import readmesh
from przemieszczenie import distance_to_aperture
def run(base,new,out):
    masks=[readmesh(p/'Maska.npz') for p in (base,new)]
    rows=[]
    for y in np.r_[np.arange(-31.25,32.,1.1),0]:
        for z in np.arange(146.3,199.,1.05):
            hits=[m.ray_cast([-336,y,z],[-226,y,z]) for m in masks]
            if not all(hits):continue
            h=[v[0]for v in hits];p=[np.array(a.position)for a in h]
            if abs(p[1][0]-p[0][0])<.12 or any(a.normal[0]>-.25 for a in h):continue
            local=np.array(p)@TO_LOCAL[:,:3].T+TO_LOCAL[:,3]
            if distance_to_aperture(local[:,1],local[:,2]).min()<2.:continue
            t=[]
            for m,a,b in zip(masks,h,p):
                n=np.array(a.normal);cross=m.ray_cast(b+.012*n,b-60*n)
                if len(cross)<2:break
                t.append(float(np.linalg.norm(b-cross[1].position)))
            if len(t)==2:rows.append([float(y),float(z),*t])
    v=np.array(rows);j=int(v[:,3].argmin())
    result=dict(liczba=len(rows),minimalne_I8_I9_mm=v[:,2:].min(0).tolist(),
              kwantyle_05_50_95=np.quantile(v[:,2:],[.05,.5,.95],axis=0).tolist(),
              najciensza_stacja_Y_Z_I8_I9=rows[j],probki=rows)
    out.write_text(json.dumps(result,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
