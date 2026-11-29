"""Paired outside-in normal rays at the stations where the outer skin moved."""
from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh
from head_parts import eye_coordinate
def measure(before,after,out):
    masks=[readmesh(p/'Maska.npz') for p in (before,after)]
    samples=[]
    for eye in ('Cam','ToF'):
        B,q,_=eye_coordinate(eye)
        for angle in np.arange(-155.,-19.,4):
            a=np.radians(angle)
            for r in np.arange(1.06,2.44,.055):
                p=q+B@np.array([0,np.sign(q[1])*25.05*r*np.cos(a),21.15*r*np.sin(a)])
                hits=[m.ray_cast(p-60*B[:,0],p+45*B[:,0]) for m in masks]
                if not all(hits):continue
                pos=[np.asarray(h[0].position) for h in hits]
                shift=np.linalg.norm(pos[0]-pos[1])
                if shift<.1:continue
                walls=[]
                for m,h,at in zip(masks,hits,pos):
                    n=np.asarray(h[0].normal)
                    cross=m.ray_cast(at+.01*n,at-40*n)
                    if len(cross)>1:walls.append(np.linalg.norm(cross[1].position-at))
                if len(walls)==2:samples.append([eye,angle,r,*walls,shift])
    minrow=min(samples,key=lambda l:l[4])
    result={'zmienione_probki':len(samples),'prog_przemieszczenia_mm':.1,
            'minimum_I3_mm':min(l[3] for l in samples),'minimum_I4_mm':minrow[4],
            'I4_najciensza_stacja_oko_kat_promien_I3_I4_ruch':minrow,
            'mediana_I3_I4_mm':np.median([l[3:5] for l in samples],axis=0).tolist()}
    out.write_text(json.dumps(result,indent=2),encoding='utf8');print(result)
if __name__=='__main__':measure(*map(Path,sys.argv[1:4]))
