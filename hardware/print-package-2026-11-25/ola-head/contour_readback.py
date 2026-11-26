"""Nominal front-to-back visibility over the full neck box in five directions."""
from itertools import product
from pathlib import Path
import json
import numpy as np
from head_surface import W,HERE
from neck_contour import hit,locator
from render_ola_head import EIGHT

VIEWS={'top':EIGHT['top'],'rear-three-quarter':EIGHT['rear-three-quarter'],
       'front-three-quarter':EIGHT['front-three-quarter'],'left':EIGHT['left'],
       'right':EIGHT['right'],'rear-left':((1.,-.9,.51),(0.,0.,1.))}
LOW=np.array([-183.,-83.,94.])
HIGH=np.array([-57.,83.,215.])

def scan(scene):
    geometry=locator(scene)
    corners=np.array(list(product(*zip(LOW,HIGH))))
    output={}
    for view,(d,up) in VIEWS.items():
        along=np.array(d)/np.linalg.norm(d)
        right=np.cross(-along,up)
        right/=np.linalg.norm(right)
        vertical=np.cross(right,-along)
        rows={}
        sampled=0
        for h in np.arange(np.floor(min(corners@vertical)),max(corners@vertical)+.01,1.25):
            for w in np.arange(np.floor(min(corners@right)),max(corners@right)+.01,1.25):
                at=right*w+vertical*h
                n,p=hit(geometry,at+650.*along,at-650.*along)
                p=np.asarray(p)
                if not n or not (np.all(p>=LOW) and np.all(p<=HIGH)): continue
                sampled+=1
                # The lower rail can also be seen beneath the fixed body.
                # Keep all visible hardware, and distinguish the upper zone.
                if n.startswith(('Ola_','D24_')) or n in ('E19_UpperYawCover','D19D_PitchBack'):continue
                key=n+(' above 155' if p[2]>155. else ' below 155')
                row=rows.setdefault(key,{'rays':0,'min':p.tolist(),'max':p.tolist()})
                row['rays']+=1
                row['min']=np.minimum(row['min'],p).round(2).tolist()
                row['max']=np.maximum(row['max'],p).round(2).tolist()
        output[view]={'sampled_neck_first_hits':sampled,'exposed_non_skin':rows}
        print(view,{k:r['rays'] for k,r in rows.items()},flush=True)
    return output

def run():
    before=W.parent/'ola-2eab1e8a-before'
    path=before/'contour-scan-before.json'
    if path.exists():old=json.loads(path.read_text())
    else:
        old=scan(before/'native-final-scene.npz')
        path.write_text(json.dumps(old))
    after=scan(W/'native-final-scene.npz')
    receipt=json.loads((HERE/'native-head-readback.json').read_text())
    data={'native_sha256':receipt['sha256'],'prior_native_sha256':'2eab1e8a964f4ec4cb615d2b58c3c1f5aca40d42e5ea49d9f0faf3b0d5c60cec',
          'nominal':True,'grid_mm':1.25,'bounds_mm':[LOW.tolist(),HIGH.tolist()],
          'note':'Parallel finite samples; below-grid slits can escape the samples. All images are separately inspected.',
          'previous':old,'current':after}
    geo=locator(W/'native-final-scene.npz')
    data['left_service_opening_witnesses']={}
    for x,z in [(-157.,145.),(-161.,132.),(-161.,126.),(-140.,145.)]:
        name,pos=hit(geo,(x,-600.,z),(x,600.,z))
        data['left_service_opening_witnesses'][str((x,z))]={'first':name,'station_mm':pos}
        assert name=='Ola_Fore_Collar',(x,z,name,pos)
    region={}
    for x in np.arange(-162.,-134.99,.75):
        for z in np.arange(123.,156.51,.75):
            name,pos=hit(geo,(x,-600.,z),(x,600.,z))
            region[name or 'background']=region.get(name or 'background',0)+1
    data['left_service_opening_extent']={'xz_mm':[[-162.,-135.],[123.,156.5]],'spacing_mm':.75,'first_hits':region}
    assert set(region)<=set(('Ola_Fore_Collar','Ola_Neck_Sleeve','Ola_Cranium','Ola_Pitchback')),region
    (HERE/'head-seam-rays.json').write_text(json.dumps(data,indent=2))

if __name__=='__main__':run()
