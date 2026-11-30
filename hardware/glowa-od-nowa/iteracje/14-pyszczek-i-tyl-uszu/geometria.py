"""Single front shell using two ovoid whisker pads and a low central chin.
All dimensions in the assembly system, in millimetres. The construction
coordinates are meridians around a transverse line inside the existing head.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RectBivariateSpline
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator,CubicHermiteSpline
from scipy.ndimage import gaussian_filter1d
import manifold3d as mf

def ease(v):
    v=np.clip(v,0.,1.)
    return v**3*(10+v*(-15+6*v))
def mesh(v,f):return mf.Manifold(mf.Mesh(v.astype('f'),f.astype('uint32')))
def ears(v,f,work):
    m=mesh(v,f);v=v.astype(float);x,y,z=v.T;zs=np.arange(201.,260.1,.75)
    envelope=[]
    for h in zs:
        p=np.vstack(m.slice(h).to_polygons());q=p[(abs(p[:,1])>42)&(abs(p[:,1])<73)]
        envelope.append(q[:,0].max())
    old=PchipInterpolator(zs,gaussian_filter1d(envelope,1.3))
    # One rear rail with a gradual increase in forward slope. Match the free
    # pinna at Z=255, ahead of the heel, then ease into its existing tangent.
    new=CubicHermiteSpline([205.,255.],[-140.6,-152.3],[-.06,-.66])
    zz=z.clip(205,255)
    dx=np.minimum(0.,new(zz)-old(zz))*ease((z-201)/8)*ease((260-z)/8)
    weight=ease((abs(y)-13)/25)*ease((x-old(z.clip(201,260))+38)/23)
    moved=v.copy();moved[:,0]+=dx*weight
    return moved.astype('f')


PIVOT=np.array([-244.,0.,151.])

def field(x,y,z):
    # First-order distance to an ellipsoid, in mm. The trailing quadrant
    # of each pad turns gently into the side of the cheek.
    def oval(cx,cy,cz,rx,ry,rz):
        u=(x-cx)/rx; v=(y-cy)/ry; w=(z-cz)/rz
        length=np.sqrt(u*u+v*v+w*w)
        grad=np.sqrt((u/rx)**2+(v/ry)**2+(w/rz)**2)
        return (length-1)*length/np.maximum(grad,.02)
    def join(a,b,r):
        return np.minimum(a,b)-r*np.log1p(np.exp(-np.abs(a-b)/r))
    # One low chin continues around the underside. Its longitudinal radius
    # is larger than its height, keeping the belly gently rounded.
    chin=oval(-251.,0.,149.1,39.0,49.,35.5)
    def pad(sign):
        side=sign*y
        retreat=.016*np.maximum(0.,side-16.)**2
        return oval(-281.8+retreat,sign*20.4,146.3,18.8,25.5,18.6)
    pads=join(pad(-1),pad(1),1.3)
    return join(chin,pads,3.2)

def surface_charts(v,f,work):
    angles=np.arange(-108.,40.1,.75)
    widths=np.arange(0.,56.1,.75)
    cache=work/'meridians-I13.npz'
    if cache.exists():
        base=np.load(cache)['s']
    else:
        body=mesh(v,f);base=np.zeros((len(angles),len(widths)))
        for i,a in enumerate(np.deg2rad(angles)):
            ray=np.array([-np.cos(a),0,np.sin(a)])
            for j,y in enumerate(widths):
                origin=PIVOT+[0,y,0]
                hits=body.ray_cast(origin+125*ray, origin-2*ray)
                if hits:base[i,j]=(np.array(hits[0].position)-origin)@ray
        base=gaussian_filter(base,.40)
        np.savez(cache,s=base)
    ang=np.deg2rad(angles)[:,None]; dy=widths[None,:]
    def value(r):return field(PIVOT[0]-r*np.cos(ang),dy,PIVOT[2]+r*np.sin(ang))
    # Select the first material from the outside. This also handles a ray
    # entering a pad before it enters the continuous cheek behind it.
    hit=np.zeros_like(base,dtype=bool);lo=np.zeros_like(base)
    for r in np.arange(90.,0.,-1.5):
        enters=(value(r)<=0)&~hit;lo[enters]=r;hit|=enters
    hi=lo+1.5
    for _ in range(14):
        mid=.5*(lo+hi);inside=value(mid)<=0
        lo=np.where(inside,mid,lo);hi=np.where(inside,hi,mid)
    goal=np.where(hit,.5*(hi+lo),base)
    # The ovoid ends inside the upper cheek. Continue its final tangent to
    # the existing shell instead of following the grazing intersection of
    # the ellipsoid into the head. The lower meridians keep their two arcs.
    delta=goal-base
    inner=52  # |Y| = 39.0 mm, measured from the median plane
    outer=69  # |Y| = 51.75 mm
    span=widths[outer]-widths[inner]
    s=np.clip((widths-widths[inner])/span,0.,1.)
    start=delta[:,inner,None]
    tangent=(delta[:,inner+1]-delta[:,inner-1])[:,None]/(widths[inner+1]-widths[inner-1])
    end=start*(1-3*s*s+2*s**3)+span*tangent*s*(1-s)**2
    surface_z=PIVOT[2]+base*np.sin(ang)
    upper=ease((surface_z-144.)/13.)*(widths>=widths[inner])[None,:]
    goal+=upper*(end-delta)
    return [RectBivariateSpline(angles,widths,a) for a in (base,goal)]

def muzzle(v,f,work,src):
    old,new=surface_charts(v,f,work)
    v=v.astype(float);x,y,z=v.T
    y=np.abs(y);dx=PIVOT[0]-x; dz=z-PIVOT[2]
    rad=np.hypot(dx,dz);ang=np.rad2deg(np.arctan2(dz,dx))
    a=ang.clip(-108,40);w=y.clip(0,56)
    before=old.ev(a,w);after=new.ev(a,w)
    # Fade into the donor over broad meridian strips, across both cheeks.
    span=ease((ang+104)/27)*ease((29-ang)/13)*ease((53-y)/12)
    # Upper end of the pad blends into the stock eye/nose bridge.
    outerz=PIVOT[2]+before*np.sin(np.deg2rad(ang))
    span*=ease((172-outerz)/9)
    # Protect the actual plug, its latch and the entire entry on the skin.
    # Every pin and locating surface remains in the original mesh coordinates.
    sample=[]
    for n in ('Nos','Rygiel_nosa'):
        d=np.load(src/(n+'.npz'));pts=d['v'];tri=pts[d['f']]
        sample.extend([pts,tri.mean(1),.5*(tri[:,0]+tri[:,1]),
                       .5*(tri[:,1]+tri[:,2]),.5*(tri[:,2]+tri[:,0])])
    gap=cKDTree(np.vstack(sample)).query(v)[0]
    clear=ease((gap-3.3)/6.2)
    # Immutable physical socket on the inside. Move the backing wall together
    # with the skin, then ease gently to zero inside the bearing structure.
    backing=ease((rad-before+32)/19)*ease((-240-x)/13)
    amount=(after-before)*span*clear*backing
    n=np.stack([-dx/np.maximum(rad,1.e-6),np.zeros_like(dx),dz/np.maximum(rad,1.e-6)],axis=1)
    return (v+amount[:,None]*n).astype('f')

def build(src,out):
    out.mkdir(parents=True,exist_ok=True);work=out.parent
    for n in ('Maska','Potylica'):
        a=np.load(src/(n+'.npz'));v,f=a['v'],a['f']
        if n=='Maska':verts=muzzle(v,f,work,src)
        else:
            verts=ears(v,f,work);d=verts[:,0]-v[:,0]
            verts[:,0]=v[:,0]+d*ease((abs(v[:,1])-20.1)/14)
        np.savez_compressed(out/(n+'.npz'),v=verts,f=f)
        print(n,np.linalg.norm(verts-v,axis=1).max(),flush=True)
if __name__=='__main__':
    import sys
    build(*map(Path,sys.argv[1:3]))
