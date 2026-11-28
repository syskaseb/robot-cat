from pathlib import Path
import json,sys,itertools
import numpy as np
from mesh_core import M,readmesh
from head_parts import transform,eye_coordinate,local_field
from layout_parts import placements
NATIVE=Path('tmp/native')
def intersects(a,b):
    x=np.asarray(a.bounding_box()).reshape(2,3);y=np.asarray(b.bounding_box()).reshape(2,3)
    return np.all(x[1]>=y[0]) and np.all(y[1]>=x[0])
def collision(a,b):
    if not intersects(a,b):return 0.
    return max(0,(a^b).volume())
def hulls_camera(B):
    d=np.load(NATIVE/'D21_Camera_OEM-solids.npz');v=d['v']@B[:,:3].T+B[:,3]
    sub=np.split(v,np.cumsum(d['counts'])[:-1]);return [M.hull_points(np.unique(p,axis=0)) for p in sub]
def run(folder):
    meta=json.loads((NATIVE/'manifest.json').read_text());poses=placements(meta)
    parts={p.stem:readmesh(p) for p in folder.glob('*.stl')}
    q={'pary_wydrukow':{},'stos_i_moduly':{},'pola':{},'wejscie':{}}
    for (a,A),(b,B) in itertools.combinations(parts.items(),2):
        q['pary_wydrukow'][a+' / '+b]=round(collision(A,B),6)
    for n,P in poses.items():
        if n=='D21_Camera_OEM':components=hulls_camera(P)
        else:components=[readmesh(NATIVE/(n+'.npz')).transform(P)]
        rows={}
        for p,A in parts.items():
            if n=='D21_Camera_OEM' and p=='Jarzmo':
                # Hulls of the full PCB occupy its screw through-holes. Only the
                # genuine OEM support plates/holes are excluded from this extra-material check.
                from head_parts import move_module
                from mesh_core import box
                old=readmesh(NATIVE/'D21_Carrier.npz')^box([-228,24.3,130],[-198.6,55.7,151.5])
                A=A-move_module(old,'Cam')
            vols=[collision(c,A) for c in components]
            if sum(vols)>1e-5:rows[p]=round(sum(vols),5)
        q['stos_i_moduly'][n]=rows
    for key in ('Cam','ToF'):
        B,p,_=eye_coordinate(key);c=transform(local_field(key),B,p)
        q['pola'][key]={k:round(collision(c,s),7) for k,s in parts.items()}
    for name,d,travel in [('Oko_Cam',-eye_coordinate('Cam')[0][:,0],38),('Oko_ToF',-eye_coordinate('ToF')[0][:,0],38),('Nos',np.array([-1.,0,0]),25),('Rygiel_nosa',np.array([0.,1.,0]),20)]:
        rows=[]
        for v in np.linspace(0,travel,29):
            moving=parts[name].translate(d*v)
            for target in (['Maska','Nos'] if name=='Rygiel_nosa' else ['Maska']):
                if target==name:continue
                vol=collision(moving,parts[target])
                if vol>.002:rows.append([round(float(v),3),target,round(vol,3)])
        q['wejscie'][name]=rows
    (folder/'osadzenie.json').write_text(json.dumps(q,indent=2))
    print('parts',[(k,v) for k,v in q['pary_wydrukow'].items() if v>.002])
    print('stock',[(k,v) for k,v in q['stos_i_moduly'].items() if v])
    print('entry',[(k,len(v),v[:1]) for k,v in q['wejscie'].items()])
if __name__=='__main__':run(Path(sys.argv[1]))
