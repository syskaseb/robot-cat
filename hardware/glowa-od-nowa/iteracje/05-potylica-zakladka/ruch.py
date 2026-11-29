"""Distances on the actual added material. Certify angular cells by rigid-body displacement."""
import json,sys
from pathlib import Path
import numpy as np
import manifold3d as mf
from mesh_core import readmesh,box,M
from head_parts import transform,eye_coordinate,local_field
from neck_fit import joint,P,Y
from stock_fit import collision
from inspect_scene import classify
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def boundary(s):
    m=s.to_mesh();return mn.meshFromFacesVerts(np.array(m.tri_verts,dtype=np.int32),np.array(m.vert_properties[:,:3],dtype=np.float32))

def run(base,scene,trial):
    get=lambda n:readmesh((base if (base/(n+'.npz')).exists() else scene)/(n+'.npz'))
    n0=get('Potylica');s0=get('Oslona_Yaw')
    n=readmesh(trial/'Potylica.stl');s=readmesh(trial/'Oslona_Yaw.stl')
    region=box([-206,-88,91],[-116,88,163])
    h=(n-n0)^region
    l=s-s0
    print('added',h.volume(),l.volume(),flush=True)
    def pack(objects):return M.batch_boolean(objects,mf.OpType.Add)
    mounts={k:[] for k in ('yaw','pitch')}
    for f in sorted(scene.glob('*.npz')):
        name=f.stem
        if name.startswith(('PITCH_','Pitch688','D22_Root_','D22_Back_')) or name in ('MG92B_Head_pitch','D19D_YawSaddle'):
            g=classify(name)
            if g in mounts:mounts[g].append(name)
    groups={k:pack([get(v) for v in items]) for k,items in mounts.items()}
    fixed=pack([get(v) for v in ('D20_F0_Open_Adapter','H19_FrontFrame_Print','D24_FrontLowerShroud','Kolnierz_staly')])
    def sweep(label,moving,target,axes):
        A,B=boundary(target),boundary(moving)
        neutral=round(collision(target,moving),7)
        b=np.array(moving.bounding_box()).reshape(2,3)
        rp=np.hypot(np.max(abs(b[:,0]-P[0])),np.max(abs(b[:,2]-P[2])))
        ry=np.hypot(np.max(abs(b[:,0]-Y[0]))+.18*rp,np.max(abs(b[:,1])))
        dims=(20 if 'y' in axes else 0,10 if 'p' in axes else 0)
        pending=[(0.,0.,*dims)];count=0;certified=[];uncertain=[];worst=[30,0,0]
        while pending:
            a,p,dy,dp=pending.pop()
            r,t=joint(a,p);xf=mr.AffineXf3f(mr.Matrix3f(*[mr.Vector3f(*row) for row in r]),mr.Vector3f(*t))
            d=mr.findDistance(A,B,xf,900.).distSq**.5;count+=1
            if d<worst[0]:worst=[float(d),a,p]
            bound=(ry*dy+rp*dp)*np.pi/180
            if d>bound+1e-5:certified.append(d-bound);continue
            if dy<=.125 and dp<=.125:
                uncertain.append([a,p,round(d,5),round(collision(transform(moving,r,t),target),6) if d<.00005 else 0]);continue
            if ry*dy>=rp*dp and dy>.125:
                pending.extend([(a+i*dy/2,p,dy/2,dp) for i in (-1,1)])
            else:pending.extend([(a,p+i*dp/2,dy,dp/2) for i in (-1,1)])
        row=dict(neutralne_mm3=neutral,n=count,najmniejszy_odczyt_mm=worst,granica_cala_mm=min(certified) if certified and not uncertain else None,nierozstrzygniete=uncertain)
        print(label,count,worst,len(uncertain),flush=True);return row
    checks={}
    pairs=[('pokrywa-nowa_tuleja',n^region,s,'p'),('dodane_potylica-mechanizm_yaw',h,groups['yaw'],'p'),('dodane_potylica-mechanizm_pitch',h,groups['pitch'],''),('dodane_potylica-stale',h,fixed,'yp'),('dodane_tuleja-stale',l,fixed,'y'),('dodane_tuleja-mechanizm_yaw',l,groups['yaw'],''),('mechanizm_pitch-dodane_tuleja',groups['pitch'],l,'p'),('jarzmo-dodane_tuleja',get('Jarzmo'),l,'p'),('maska-dodane_tuleja',get('Maska'),l,'p')]
    for lbl,a,b,ax in pairs:
        checks[lbl]=sweep(lbl,a,b,ax)
        (trial/'ruch.json').write_text(json.dumps({'ruch':checks,'czesci':mounts},indent=1))
    checks['wsuw_maski_mm3']=[[i,collision(get('Maska').translate([-i,0,0]),n)] for i in (0,.5,1,2,4,8,16,32)]
    checks['F0_mm3']={v:collision(part,get('D20_F0_Open_Adapter')) for v,part in [('I4',s0),('I5',s)]}
    checks['pole_mm3']={}
    for name in ('Cam','ToF'):
        B,p,_=eye_coordinate(name);field=transform(local_field(name),B,p);checks['pole_mm3'][name]=[collision(field,n),collision(field,s)]
    (trial/'ruch.json').write_text(json.dumps({'ruch':checks,'czesci':mounts},indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
