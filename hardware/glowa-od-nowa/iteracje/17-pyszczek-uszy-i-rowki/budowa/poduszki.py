"""Two tangent ovoids over a small chin; sampling meridians preserves the inner mount."""
from pathlib import Path
import numpy as np,sys,json
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from geometria import ease
from mesh_core import readmesh
ORIGIN=np.array([-244.,0.,151.])
def oval(x,y,z,cx,cy,cz,ax,ay,az):
    u=(x-cx)/ax;v=(y-cy)/ay;w=(z-cz)/az
    l=np.sqrt(u*u+v*v+w*w)
    grad=np.sqrt((u/ax)**2+(v/ay)**2+(w/az)**2)
    return (l-1)*l/np.maximum(grad,.02)
def tangent(a,b,r):
    return np.minimum(a,b)-r*np.log1p(np.exp(-np.abs(a-b)/r))
def field(x,y,z):
    chin=oval(x,y,z,-250.6,0.,149.4,38.3,47.,35.2)
    def cheek(s):
        yy=s*y
        return oval(x,y,z,-280.35+.0135*np.maximum(yy-17.5,0.)**2,s*20.8,146.15,20.75,24.5,19.65)
    return tangent(tangent(cheek(-1),cheek(1),.72),chin,1.9)
def build(base,work):
    m=readmesh(base/'Maska.npz');a=np.load(base/'Maska.npz');v=a['v'].astype(float);f=a['f']
    angles=np.arange(-107.,40.1,.8);width=np.arange(0.,55.1,.7)
    mer=np.deg2rad(angles)[:,None];dy=width[None,:]
    old=np.zeros((len(angles),len(width)))
    for i,angle in enumerate(mer[:,0]):
        n=np.array([-np.cos(angle),0,np.sin(angle)])
        for k,r in enumerate(width):
            p=ORIGIN+[0,r,0];h=m.ray_cast(p+105*n,p-2*n)
            if h:old[i,k]=(np.array(h[0].position)-p)@n
    old=gaussian_filter(old,.45)
    def dist(r):return field(ORIGIN[0]-r*np.cos(mer),dy,ORIGIN[2]+r*np.sin(mer))
    low=np.zeros_like(old);hit=np.zeros_like(old,dtype=bool)
    for r in np.arange(84.,0.,-1.):
        q=(dist(r)<=0)&~hit;low[q]=r;hit|=q
    high=low+1.
    for _ in range(12):
        mid=(low+high)*.5;q=dist(mid)<=0;low=np.where(q,mid,low);high=np.where(q,high,mid)
    delta=np.where(hit,(low+high)*.5-old,0.)
    # Fade the measured tangent across the outer cheek before the ellipsoid
    # becomes tangent to the sampling ray.
    i=np.searchsorted(width,38.2);j=np.searchsorted(width,50.4)
    t=np.clip((width-width[i])/(width[j]-width[i]),0,1)
    ext=delta[:,i,None]*(1-3*t*t+2*t**3)+(delta[:,i,None]-delta[:,i-1,None])/.7*(width[j]-width[i])*(t-2*t*t+t**3)
    delta=np.where((width>=width[i])[None,:],ext,delta)
    x,y,z=v.T;s=abs(y);r=np.hypot(x-ORIGIN[0],z-ORIGIN[2])
    ang=np.degrees(np.arctan2(z-ORIGIN[2],ORIGIN[0]-x))
    ac=ang.clip(angles[0],angles[-1]);wc=s.clip(0,width[-1])
    before=RectBivariateSpline(angles,width,old).ev(ac,wc)
    d=RectBivariateSpline(angles,width,delta).ev(ac,wc)
    skin_z=ORIGIN[2]+before*np.sin(np.deg2rad(ang))
    weight=ease((ang+103.)/25)*ease((32.-ang)/15)*ease((174.-skin_z)/10.)
    weight*=ease((r-before+31.)/20.)*ease((ORIGIN[0]-x-1.)/14.)*ease((52.-s)/10.)
    stock=[]
    for n in ('Nos','Rygiel_nosa'):
        a=np.load(base/(n+'.npz'));tri=a['v'][a['f']];stock.extend([a['v'],tri.mean(1),.5*(tri[:,0]+tri[:,1]),.5*(tri[:,1]+tri[:,2]),.5*(tri[:,2]+tri[:,0])])
    weight*=ease((cKDTree(np.vstack(stock)).query(v)[0]-3.4)/6.7)
    # Keep the whole internal nose saddle, including the side returns above the latch.
    weight*=1.-ease((16.-s)/6.)*ease((z-153.)/5.)*ease((x+294.)/6.)
    u=weight*d;v[:,0]+=u*(x-ORIGIN[0])/np.maximum(r,.01);v[:,2]+=u*(z-ORIGIN[2])/np.maximum(r,.01)
    work.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(work/'Maska.npz',v=v.astype('f'),f=f)
    print('Local radial delta (mm)',u.min(),u.max(),flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
