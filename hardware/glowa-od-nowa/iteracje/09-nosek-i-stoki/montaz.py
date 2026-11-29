"""Tests at the moving insert, its supporting material and the unmodified optics."""
from pathlib import Path
import json,sys,numpy as np,trimesh
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from mesh_core import readmesh
from head_parts import eye_coordinate,local_field,transform
from stok import TO_LOCAL,TO_WORLD,CENTER,SEAT
from zakres import boundary

def translation(fixed,moving,direction,travel):
    stationary=boundary(fixed);part=boundary(moving)
    pending=[(travel/2,travel/2)];bounds=[];sample=[];unresolved=[]
    while pending:
        x,r=pending.pop();shift=mr.Vector3f(*(direction*x))
        distance=mr.findDistance(stationary,part,mr.AffineXf3f.translation(shift),1600.).distSq**.5
        sample.append((distance,x));lower=distance-r-.00015
        if lower>.025 or r<.013:
            bounds.append(lower)
            if lower<=0:unresolved.append(x)
        else:pending.extend([(x-r/2,r/2),(x+r/2,r/2)])
    return dict(pelny_skok_mm=travel,pomiary=len(sample),najmniejszy_odczyt_mm_i_skok=min(sample),
                dolna_granica_mm=min(bounds),nierozstrzygniete=unresolved)

def topology(v,f):
    m=mn.meshFromFacesVerts(np.array(f,'i'),np.array(v,'f'))
    t=trimesh.Trimesh(v,f,process=False)
    return dict(trojkaty=len(f),zamknieta=bool(t.is_watertight),spojna_orientacja=bool(t.is_winding_consistent),
                skladowe=int(t.body_count),pary_samoprzeciec=len(mr.findSelfCollidingTriangles(m)))

def first_wall(m,y,z):
    h=m.ray_cast([-338,y,z],[-231,y,z])
    if not h:return None
    p=np.array(h[0].position);n=np.array(h[0].normal)
    hits=m.ray_cast(p+.013*n,p-65*n)
    if len(hits)<2:return None
    return [float(p[0]),float(np.linalg.norm(p-hits[1].position)),*n.tolist()]

def local_sections(mask,nose):
    m=mask.transform(TO_LOCAL);part=nose.transform(TO_LOCAL)
    p0=np.array([4.,151.-CENTER]);direction=p0/np.linalg.norm(p0)
    lip=[]
    for dl in [0,.25,.5,.75,1.,1.5,2.,3.]:
        y,h=p0+dl*direction;lip.append([dl,first_wall(m,y,CENTER+h)])
    support={}
    for d in [4.,12.,24.]:
        x=SEAT+d
        for label,axis in [('Y',np.array([0.,1.,0.])),('Z',np.array([0.,0.,1.]))]:
            center=np.array([x,0.,CENTER]);rows=[]
            for sign in [-1,1]:
                hits=m.ray_cast(center,center+sign*axis*40)
                rows.append([float(np.linalg.norm(np.asarray(h.position)-center)) for h in hits[:2]])
            support[f'{d:g}/{label}']=dict(od_srodka_do_pierwszej_i_drugiej_granicy_mm=rows,
                material_mm=[float(r[1]-r[0]) if len(r)==2 else None for r in rows])
    angles={}
    for th in range(0,360,10):
        a=np.deg2rad(th);u=np.array([np.cos(a),np.sin(a)])
        # Use the actual projected triangle, then measure material outward across the receiver.
        from stok import perimeter
        theta,r,_=perimeter();radius=np.interp(a,theta,r,period=2*np.pi)
        y,h=u*(radius*1.025+.35)
        face=m.ray_cast([-335,y,CENTER+h],[-226,y,CENTER+h])
        if not face:continue
        x=face[0].position[0]+3.
        hits=m.ray_cast([x,0,CENTER],[x,90*u[0],CENTER+90*u[1]])
        d=[float(np.linalg.norm(np.array(s.position)[1:]-[0,CENTER])) for s in hits]
        near=[(i,j) for i,j in zip(d[::2],d[1::2]) if i<=radius*1.025+.85 and j>=radius*1.025+.35]
        angles[str(th)]=[radius,x,near[0][1]-near[0][0] if near else None]
    overhang={}
    for a in (20,35,55,125,145,160):
        th=np.deg2rad(a);from stok import perimeter
        t,r,_=perimeter();d=np.interp(th,t,r,period=2*np.pi);dy,dz=np.cos(th),np.sin(th)
        head=part.ray_cast([-337,.972*d*dy,CENTER+.972*d*dz],[-231,.972*d*dy,CENTER+.972*d*dz])
        skin=m.ray_cast([-337,1.07*d*dy,CENTER+1.07*d*dz],[-231,1.07*d*dy,CENTER+1.07*d*dz])
        if head and skin:overhang[str(a)]=skin[0].position[0]-head[0].position[0]
    return dict(rant_Y4_Z151_i_odsuw_promieniowy=lip,prowadzenie_trzpienia=support,
                scianka_promieniowa_3mm_za_wlotem=angles,roznica_X_czolo_noska_a_maski_mm=overhang)

def run(base,new,oem,out):
    from optyka import check
    names=['Maska','Nos','Rygiel_nosa','Oko_Cam','Oko_ToF','Jarzmo','Potylica']
    parts={n:readmesh(new/(n+'.npz')) for n in names}
    mask,nose,pin=(parts[n] for n in names[:3])
    data={}
    for label,folder in [('I8',base),('I9',new)]:
        v=[readmesh(folder/(s+'.npz')) for s in ('Maska','Nos')]
        data[label]=local_sections(*v)
    data['pary_mm3']={n:(mask^part).volume() for n,part in parts.items() if n!='Maska'}
    data['pola_mm3']={};check(oem,new,out/'moduly.json')
    for eye in ['Cam','ToF']:
        B,q,_=eye_coordinate(eye);field=transform(local_field(eye),B,q)
        data['pola_mm3'][eye]=[(mask^field).volume(),(nose^field).volume()]
    data['neutralny_nosek_mask_mm']=mask.min_gap(nose,10)
    data['topologia']={}
    for n in ('Maska','Nos'):
        q=np.load(new/(n+'.npz'));data['topologia'][n]=topology(q['v'],q['f'])
        m=trimesh.load_mesh(out/'STL'/(n+'.stl'),process=True)
        data['topologia'][n+'_STL']=topology(m.vertices,m.faces)
    data['ciagly_wsuw']={}
    axis=-TO_WORLD[:,0];y=np.array([0.,1.,0.])
    for tag,fixed,moving,direction,length in [('nosek_bez_rygla',mask,nose,axis,62.),
                            ('rygiel_trzpien',nose,pin,y,16.)]:
        data['ciagly_wsuw'][tag]=translation(fixed,moving,direction,length)
    from rygiel import route
    data['droga_rygla']=route(parts)
    data['wyciaganie_z_ryglem_skok_mm_i_przeciecia_mm3']=[
        [s,(nose.translate(s*axis)^pin).volume(),(pin.translate(s*axis)^mask).volume()] for s in (0.,.10,.2,.35,.5,1.)]
    (out/'montaz.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
