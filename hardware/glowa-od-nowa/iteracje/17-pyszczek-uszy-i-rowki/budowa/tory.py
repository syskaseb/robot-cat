"""Rounded engraving along spatial paths on the raised cheek, meeting at three real surface junctions."""
from pathlib import Path
import numpy as np,sys,json,shutil
import manifold3d as mf
from mesh_core import readmesh
from linie import spline,points,norm
from rzut import axes,proj,register
from geometria import ease

def spatial(ctrl,side,direction):
    guide=spline(ctrl,.37);guide[:,1]*=side
    n=np.tile(norm(np.array(direction,dtype=float)),(len(guide),1));n[:,1]*=side
    return guide+12*n,n

def run(base,reference,out):
    out.mkdir(parents=True,exist_ok=True)
    mask=readmesh(base/'Maska.npz');rear=readmesh(base/'Potylica.npz')
    blockers=[readmesh(base/(n+'.npz')) for n in ('Oko_Cam','Oko_ToF','Nos')]
    photo=json.loads(reference.read_text(encoding='utf-8-sig'))['ola-cat-reference.jpg']
    def xyz(y,z):
        return list(mask.ray_cast([-350,y,z],[-70,y,z])[0].position)
    node=xyz(17.25,175.6)
    fork=xyz(0.,143.7)
    lower=xyz(0.,154.1)
    pad=[node,[-277.,23.4,172.5],[-284.7,28.8,169.9],[-288.,34.4,165.4],[-287.5,37.,162.6],[-287.3,39.1,159.3],[-285.0,41.9,153.7],[-284.,42.6,150.2],[-286.8,41.,147.6],[-291.5,37.1,144.4],[-296.4,30.5,141.9],[-299.,23.8,140.8],[-298.,14.,140.4],[-295.8,6.1,141.7],fork]
    pad_uv=np.array([proj(p,'skos').tolist() for p in pad])
    pad_uv[1:11,0]-=np.array([3.,10.,15.,17.,19.,21.,21.,18.,13.,8.])
    # A gentle turn starts below the inner eye corner and ends at the near
    # cheek. The two sides share these physical guides by reflection.
    pad_uv[1,0]=.58*pad_uv[0,0]+.42*pad_uv[3,0]
    pad_uv[2,0]=.30*pad_uv[0,0]+.70*pad_uv[3,0]
    from obwod import charts,B,off,CENTER
    local,nose,radius,xat=charts(base)
    theta=np.radians(16.);radius_at=radius(theta)+.8
    contact=off+B@np.array([xat(local,theta,radius_at),radius_at*np.cos(theta),CENTER+radius_at*np.sin(theta)])
    socket_uv=proj(contact,'skos')
    arc=np.linspace(0,1,7)[:,None]
    nose_guide=(1-arc)*pad_uv[0]+arc*socket_uv
    nose_guide[:,1]-=1.5*np.sin(np.pi*arc[:,0])
    cheek_end=pad_uv[7]
    from rzut import hit
    end_xyz=hit(mask,cheek_end,'skos')[0]
    azi=np.degrees(np.arctan2(end_xyz[1],-198.-end_xyz[0]))
    mask_nose=np.load(base/'Nos.npz')['v'];uv=proj(mask_nose,'skos');nose_uv=uv[:,uv[1].argmax()]
    ref_anchor=register((1063,444),'skos')
    def camera(p,s):
        uv=spline(p,.8);rt,up,dr=axes('skos')
        plane=np.array([-228.,0.,209.])+(uv[:,0,None]-380)*rt*260/740+(370-uv[:,1,None])*up*260/740
        o=plane+220*dr;n=np.tile(dr,(len(uv),1));o[:,1]*=s;n[:,1]*=s
        return o,n
    def whisk(key,s):
        uv=np.array([register(a,'skos')+nose_uv-ref_anchor for a in photo[key]])
        length=(.333 if key=='wasy_gora' else .452)*178.5
        a=np.radians(10.9);start=pad_uv[4].copy() if key=='wasy_gora' else .85*pad_uv[5]+.15*pad_uv[6]
        if key=='wasy_dol':start[1]+=1.7
        u=np.linspace(0,1,7)
        uv=start+u[:,None]*length*np.array([np.cos(a),np.sin(a)])
        uv[:,1]+=(1.9 if key=='wasy_gora' else 2.6)*np.sin(np.pi*u)
        return camera(uv,s)
    end=proj(node,'front')
    brow=[]
    for px,py in [(307,258),(315,291),(323,333),(329.5,366),(334.5,392),(337.5,412),(338.6,430),(337.6,439),(335.4,447),(333.7,452),(331.0,458)]:
        try:p=xyz((380-px)*260/740,209+(370-py)*260/740)
        except IndexError:continue
        brow.append(proj(p,'skos'))
    brow.append(pad_uv[0])
    def forehead(s):
        # The upper run is exposed in front. At the inner orbital corner the
        # same path turns onto the oblique cheek instead of crossing the seat.
        ctrl=[(307,258),(315,291),(323,333),(329.5,366),(334.5,392),(337.5,412),(338.6,430)]
        o1,n1=points('front',s,ctrl)
        y=(380-338.6)*260/740;z=209+(370-430)*260/740
        p=xyz(y,z);q=proj(p,'skos')
        tail=[q,proj(xyz(14.55,185.8),'skos'),proj(xyz(15.25,182.5),'skos'),proj(xyz(16.05,179.6),'skos'),pad_uv[0]]
        o2,n2=camera(tail,s)
        return np.vstack([o1,o2[1:]]),np.vstack([n1,n2[1:]])
    routes=[
        ('czolo',.68,.44,forehead),
        ('skron',.57,.35,lambda s:points('lat',s,[(96,216),(86,214),(75,208.3),(62,204),(52,201.4),(43,199.2),(38,198.8)])),
        ('policzek',.55,.30,lambda s:points('lat',s,[(96,156),(83,154),(70,151.6),(55,149.5),(43,148.8),(38.7,149.),(azi,end_xyz[2])])),
        ('poduszka',.59,.37,lambda s:camera(pad_uv,s)),
        ('do_nosa',.51,.31,lambda s:camera(nose_guide,s)),
        ('rozdzial',.50,.29,lambda s:points('YZ',s,[(0.,lower[2]),(0.,150.6),(0.,147.6),(0.,fork[2])])),
        ('wasy_gora',.71,.46,lambda s:whisk('wasy_gora',s)),
        ('wasy_dol',.60,.33,lambda s:whisk('wasy_dol',s))]
    cuts=[];report=[]
    for name,w,depth,get in routes:
        for side in ((1,) if name=='rozdzial' else (1,-1)):
            origins,dirs=get(side);segments=[];path=[];normal=[];ds=[]
            for o,n in zip(origins,dirs):
                h=mask.ray_cast(o,o-300*n)
                good=bool(h)
                if good:
                    p=np.array(h[0].position);nv=np.array(h[0].normal)
                    good=nv@n>.07 and (not path or np.linalg.norm(p-path[-1])<3.)
                if good and any(g.ray_cast(o,p-.045*n) for g in [rear,*blockers]):good=False
                if good:
                    h=mask.ray_cast(p-.01*nv,p-30*nv)
                    floor=np.linalg.norm(np.array(h[0].position)-p) if h else 30.
                    d=min(depth,floor-1.6);good=d>.045
                if good:
                    path.append(p);normal.append(nv);ds.append(d)
                else:
                    if len(path)>4:segments.append((np.array(path),np.array(normal),np.array(ds)))
                    path=[];normal=[];ds=[]
            if len(path)>4:segments.append((np.array(path),np.array(normal),np.array(ds)))
            for path,normal,ds in segments:
                ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
                
                
                if ar[-1]<2.2:continue
                cuts.append((name,side,path,normal,ds,w,depth))
                report.append(dict(linia=name,strona_Y=side,dlugosc_mm=round(ar[-1],3),szerokosc_nominalna=2*w,glebokosc_nominalna=depth,tor_XYZ=path[::2].tolist(),koniec=path[-1].tolist()))
    from frez import cut
    cut(base,out,cuts)
    (out.parent/'linie.json').write_text(json.dumps(report,indent=1),encoding='utf8')
    print([(a['linia'],a['strona_Y'],a['dlugosc_mm']) for a in report],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
