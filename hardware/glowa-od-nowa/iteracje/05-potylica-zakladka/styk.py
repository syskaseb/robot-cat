from pathlib import Path
import json,sys
import numpy as np
from meshlib import mrmeshpy as mr
from mesh_core import readmesh,box
from neck_fit import joint
from stock_fit import collision
from ruch import boundary
def run(base,scene,trial):
    get=lambda n:readmesh((base if (base/(n+'.npz')).exists() else scene)/(n+'.npz'))
    old=get('Potylica');n=readmesh(trial/'Potylica.stl');s=readmesh(trial/'Oslona_Yaw.stl')
    box0=box([-206,-88,91],[-116,88,163]);h=(n-old)^box0
    a=boundary(h);result={}
    for name in json.loads((trial/'ruch.json').read_text())['czesci']['pitch']:
        part=get(name);b=boundary(part);g=mr.findDistance(a,b,None,4.)
        if g.distSq<.15**2:
            pt=g.a.proj.point;coords=[pt.x,pt.y,pt.z]
            result[name]={'XYZ_mm':coords,'odstep_mm':g.distSq**.5,'I4_cala_mm3':collision(old,part),'I5_cala_mm3':collision(n,part),'nowa_objetosc_mm3':collision(h,part)}
    a=boundary(s);b=boundary(n^box0);steps=np.linspace(-10,10,401);values=[]
    for p in steps:
        r,t=joint(0,p);xf=mr.AffineXf3f(mr.Matrix3f(*[mr.Vector3f(*row) for row in r]),mr.Vector3f(*t))
        g=mr.findDistance(a,b,xf,4.)
        values.append(g.distSq**.5)
    i=int(np.argmin(values));
    # Radius bound uses the four corners of the tested X/Z clipping box.
    rp=max(np.hypot(x+159,z-121) for x in (-206,-116) for z in (91,163))
    result['zakladka']={'krok_stopnie':.05,'poz':len(steps),'min_mm':values[i],'pitch_stopnie':steps[i],'minus10_plus10_mm':[values[0],values[-1]],'dolne_oszacowanie_ciagle_mm':values[i]-rp*np.radians(.025)-.0001}
    (trial/'styk.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
