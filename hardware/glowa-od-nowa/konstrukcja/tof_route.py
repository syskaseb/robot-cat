"""One grouped head passage for EXT011–014, with both endpoint sets.
The fixed-body lengths and neutral port are taken from the installed PCA9685 layout.
No stock length or cut measurement is inferred for the physical conductors."""
from pathlib import Path
import sys,json
import numpy as np
from mesh_core import readmesh
from mesh_core import clean
from head_parts import transform
from neck_fit import joint
from layout_parts import placements

def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def tube(points,rad,steps=14):
    tang=unit(np.gradient(points,axis=0))
    ref=np.array([0.,0.,1.]);w=unit(np.cross(tang,ref))
    bad=np.linalg.norm(w,axis=1)<.9
    if np.any(bad):w[bad]=unit(np.cross(tang[bad],[0.,1.,0.]))
    h=unit(np.cross(tang,w))
    rings=[points+rad*(np.cos(a)*w+np.sin(a)*h) for a in np.linspace(0,2*np.pi,steps,endpoint=False)]
    v=np.vstack(rings);n=len(points);f=[]
    for i in range(steps):
        j=(i+1)%steps
        for k in range(n-1):
            a=i*n+k;b=j*n+k;f.extend([(a,b,b+1),(a,b+1,a+1)])
    for i in range(1,steps-1):f.extend([(0,(i+1)*n,i*n),(n-1,(i+1)*n-1,(i+2)*n-1)])
    return clean(v,f)
def head_path(start,end,t0):
    t=np.linspace(0,1,85)[:,None];t1=np.array([1.,0,0])
    # The first broad bend leaves the back of the pad. The near horizontal
    # tangent at the original passage matches the shared loop in the neck.
    v=np.linalg.norm(end-start);b=start+t0*.38*v;c=end-t1*.31*v
    p=(1-t)**3*start+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*end
    first=3*((1-t)**2*(b-start)+2*(1-t)*t*(c-b)+t*t*(end-c))
    second=6*((1-t)*(c-2*b+start)+t*(end-2*c+b))
    r=np.linalg.norm(first,axis=1)**3/np.maximum(np.linalg.norm(np.cross(first,second),axis=1),1e-8)
    return p,float(r.min())
def load(src,reference):
    data=json.loads(reference.read_text(encoding='utf8'))
    wire=json.loads((src/'koncowki.json').read_text(encoding='utf8'))['D21_ToF_Lead_Prototype']
    b=placements(['D21_ToF'])['D21_ToF'];starts=np.array([r['start'] for r in wire])@b[:,:3].T+b[:,3]
    runs=[head_path(a,np.asarray(w['end']),b[:,0]) for a,w in zip(starts,wire)]
    return data,runs
def pieces(src,reference):
    data,runs=load(src,reference)
    # Use the true four 2.1 mm outside diameters as they leave the four pads.
    # Their rear group fits inside a circle R2.90 at the original head passage.
    leads=[tube(p,1.05) for p,_ in runs]
    for r in data['pozowane']:
        y,p=r['yaw'],r['pitch'];rot,t=joint(y,p)
        group=tube(np.asarray(r['grupa']),2.95)
        yield y,p,[transform(s,rot,t) for s in leads]+[group]
def run(src,reference,parts,out):
    out.mkdir(exist_ok=True,parents=True);data,runs=load(src,reference)
    checks=[];length=[]
    for i,((ps,rad),fixed) in enumerate(zip(runs,data['stale'])):
        # Original individual cables use staggered 258.5 / 251.5 mm movable
        # lengths; the group centreline is distinct from these four conductors.
        free=(258.5,251.5,258.5,251.5)[i]
        l=float(np.linalg.norm(np.diff(ps,axis=0),axis=1).sum())
        length.append(dict(zyla=fixed['zyla'],JP3=fixed['JP3'],pole_modulu=ps[0].tolist(),pin_PCA=fixed['koniec'],odcinek_glowy_mm=l,R_glowy_os_mm=rad,ruchomy_mm=free,staly_mm=fixed['dlugosc'],projekt_z_koncami_mm=l+free+fixed['dlugosc']+12,pomiar_fizyczny_mm=None))
    pitch={n:readmesh(parts/(n+'.stl')).simplify(.06) for n in ('Maska','Potylica','Jarzmo','Oko_ToF','Nos')}
    yaw={'Oslona_Yaw':readmesh(parts/'Oslona_Yaw.stl').simplify(.055),'D19D_YawSaddle':readmesh(src/'D19D_YawSaddle.npz').simplify(.055)}
    fixed={n:readmesh(src/(n+'.npz')).simplify(.07) for n in ('H19_FrontFrame_Print','D22_CSI_ParkingClip','Ola_Fore_Collar','D24_FrontLowerShroud')}
    if (parts/'Kolnierz_staly.stl').exists():fixed['Ola_Fore_Collar']=readmesh(parts/'Kolnierz_staly.stl')
    for y,p,grp in pieces(src,reference):
        rows={}
        for co,allparts in [('p',pitch),('y',yaw),('f',fixed)]:
            rot,t=joint(y,p if co=='p' else 0) if co!='f' else (np.eye(3),np.zeros(3))
            chunks=[transform(s,rot.T,-rot.T@t) for s in grp]
            for n,m in allparts.items():
                for i,ss in enumerate(chunks):
                    common=ss^m
                    if common.volume()>.008:rows[f'{n}/{i}']=[round(common.volume(),3),np.round(common.bounding_box(),1).tolist()]
        checks.append([y,p,rows])
    (out/'ToF-przebieg.json').write_text(json.dumps(dict(przewody=length,kolizje=checks,uwaga='Przebieg grupowy od rejonu lutowania do JP3; niezweryfikowana długość fizyczna każdego przewodu.'),ensure_ascii=False,indent=2),encoding='utf8')
    print('lengths',[(a['zyla'],round(a['projekt_z_koncami_mm'],1),round(a['R_glowy_os_mm'],1)) for a in length],flush=True)
    for y,p,d in checks:
        if d:print(y,p,d,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
