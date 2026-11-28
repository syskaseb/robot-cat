from pathlib import Path
import sys,json, numpy as np
from mesh_core import M,readmesh
from neck_fit import FIX,YAW,joint,inv
from head_parts import transform
folder=Path(sys.argv[1]);native=Path('tmp/native')
parts={n:readmesh(folder/(n+'.stl')) for n in ['Maska','Potylica','Jarzmo']}
results={}
def overlap(a,b):
    c=a^b
    if c.volume()<1e-4:return None
    return [round(c.volume(),3),np.round(c.bounding_box(),2).tolist()]
for x,y in [('Maska','Potylica'),('Maska','Jarzmo'),('Potylica','Jarzmo')]:
 print(x,y,overlap(parts[x],parts[y]),flush=True)
for n in FIX+YAW:
 if not(native/(n+'.npz')).exists():continue
 b=readmesh(folder/'Oslona_Yaw.stl' if n=='Ola_Neck_Sleeve' and (folder/'Oslona_Yaw.stl').exists() else native/(n+'.npz')).simplify(.035)
 if n=='Ola_Fore_Collar' and (folder/'Kolnierz_staly.stl').exists():b=readmesh(folder/'Kolnierz_staly.stl').simplify(.025)
 rows=[]
 for y in ([-20,-10,0,10,20] if n in FIX else [0]):
    for p in [-10,-5,0,5,10]:
        tgt=inv(b,y,p)
        for k,a in parts.items():
            val=overlap(a,tgt)
            if val:rows.append([y,p,k,*val])
 results[n]=rows
 if rows:
    worst=max(rows,key=lambda row:row[3]);print(n,len(rows),worst,flush=True)
 else:print(n,'clear sampled',flush=True)
(folder/'kolizje-wstepne.json').write_text(json.dumps(results))

