"""Contacts of the added posterior shell at the actual combined end positions."""
from pathlib import Path
import json,sys,numpy as np,manifold3d as mf
from mesh_core import readmesh,M
from neck_fit import joint
from head_parts import transform,eye_coordinate,local_field
from stock_fit import collision
from zakres import sweep
def run(base,new,scene,out):
    def get(n):
        p=base/(n+'.npz')
        return readmesh(p if p.exists() else scene/p.name)
    s=readmesh(new/'Potylica.npz')-get('Potylica')
    groups={'stale':['Kolnierz_staly','H19_FrontFrame_Print','D24_FrontLowerShroud','D20_F0_Open_Adapter'],
            'obrot':['Oslona_Yaw','D19D_YawSaddle','MG92B_Head_pitch']}
    result={'przyrost_mm3':s.volume()}
    for key,names in groups.items():
        fixed=M.batch_boolean([get(n) for n in names],mf.OpType.Add)
        rows=[]
        for y in ([-20,0,20] if key=='stale' else [0]):
            for p in (-10,0,10):
                R,t=joint(y,p);cur=transform(s,R,t)
                rows.append([y,p,*[round(collision(cur,get(n)),4) for n in names]])
        result[key]={'czesci':names,'mm3':rows}
        print(key,rows,flush=True)
        if max(max(r[2:]) for r in rows)<.001:
            result[key]['ciagly']=sweep(s,fixed,20 if key=='stale' else 0,10)
        out.write_text(json.dumps(result,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
