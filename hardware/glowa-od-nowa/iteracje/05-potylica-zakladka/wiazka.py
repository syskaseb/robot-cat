from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh
from cable import sample,band
from head_parts import transform
from neck_fit import joint
def run(base,cache,model):
    shells=[('I4',readmesh(base/'Potylica.npz'),readmesh(base/'Oslona_Yaw.npz')),('I5',readmesh(model/'Potylica.stl'),readmesh(model/'Oslona_Yaw.stl'))]
    res={}
    for label,h,s in shells:
        row={}
        for key,part,zone in [('ToF_pot',h,'ruch/tof-pitch.stl'),('ToF_tuleja',s,'ruch/tof-yaw.stl'),('CSI_pot',h,'miejsce/csi-w-pitch.stl')]:
            q=part^readmesh(cache/zone);row[key]=round(q.volume(),6)
        cables=[]
        for y in (-20,-10,0,10,20):
            for p in (-10,-5,0,5,10):
                x,w,n,_=sample(y,p);r,t=joint(y,0);f=transform(band(x,w,n),r.T,-r.T@t)
                hit=s^f;cables.append([y,p,round(hit.volume(),6)])
        row['CSI_tuleja']=cables;res[label]=row
        print(label,row,flush=True)
    (model/'wiazki.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
