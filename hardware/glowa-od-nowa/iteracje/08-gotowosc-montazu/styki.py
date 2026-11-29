"""Compare intersections in the occupied rear bay with the complete installed units."""
from pathlib import Path
import sys,json,numpy as np
from mesh_core import readmesh,M
from neck_fit import inv
from stock_fit import collision
from inspect_scene import classify
def verify(base,scene,new,out):
    s0=readmesh(base/'Oslona_Yaw.npz');s1=readmesh(new)
    forms=(s0,s1);rows={};added=s1-s0
    for path in sorted(scene.glob('*.npz')):
        n=path.stem
        if n=='Oslona_Yaw':continue
        with np.load(path) as d:v=d['v'];lo=v.min(0);hi=v.max(0)
        if hi[0]<-123 or lo[0]>-37 or hi[1]<-68 or lo[1]>95 or hi[2]<126 or lo[2]>177:continue
        try:m=readmesh(path)
        except ValueError:m=M.hull_points(v)
        group=classify(n)
        poses=[(y,0) for y in range(-20,21,5)] if group=='fixed' else ([(0,p)for p in (-10,0,10)]if group=='pitch' else [(0,0)])
        results=[]
        for y,p in poses:
            from head_parts import transform
            from neck_fit import joint
            t=inv(m,y,0) if group=='fixed' else (transform(m,*joint(0,p)) if group=='pitch' else m)
            vols=[round(collision(k,t),5) for k in forms]
            if max(vols)>.00002:results.append([y,p,*vols])
        if results:rows[n]=results
    out.write_text(json.dumps(rows,indent=1));print([(n,np.max(np.array(r)[:,2:],axis=0).tolist()) for n,r in rows.items()])
if __name__=='__main__':verify(*map(Path,sys.argv[1:5]))
