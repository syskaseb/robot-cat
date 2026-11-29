"""Move the actual anterior sheet to the transverse guides, retaining triangle connectivity
at the orbital boundary. The socket is reconstructed separately within the shared chart."""
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from head_parts import eye_coordinate
from model import fade
from stok import TO_LOCAL,TO_WORLD,perimeter,CENTER,SEAT
import manifold3d as mf
from mesh_core import M
from functools import lru_cache
@lru_cache(maxsize=1)
def aperture_planes():
    _,r,uv=perimeter();return ConvexHull(uv*r[:,None]).equations

def distance_to_aperture(y,z):
    eq=aperture_planes()
    return np.max(y[:,None]*eq[:,0]+(z[:,None]-CENTER)*eq[:,1]+eq[:,2],axis=1)
def weights(y,z,x,chart,width):
    world=np.stack((x,y,z),axis=-1)@TO_WORLD[:,:3].T+TO_WORLD[:,3]
    eye=np.zeros_like(y)+80.
    for name in ('Cam','ToF'):
        B,q,_=eye_coordinate(name);v=(world-q)@B
        eye=np.minimum(eye,(np.hypot(v[...,1]/25.05,v[...,2]/21.15)-1)*21.15)
    return fade(-3.5,4.0,width(z)-abs(y))*fade(.9,6.,eye)*fade(145.8,152.,z)*(1-fade(188.,198.,z))
def deform(base,mask,chart,width):
    from scipy.ndimage import gaussian_filter
    from scipy.interpolate import RegularGridInterpolator
    d=np.load(base/'Maska.npz');orig=d['v'].astype(float);f=d['f']
    local=orig@TO_LOCAL[:,:3].T+TO_LOCAL[:,3]
    g1=np.arange(-91,92)*.45;g2=142.+np.arange(131)*.45
    yy,zz=np.meshgrid(g1,g2,indexing='ij');source=np.zeros_like(yy)
    for k in np.ndindex(yy.shape):
        hit=mask.ray_cast([-340.,yy[k],zz[k]],[-220.,yy[k],zz[k]])
        source[k]=hit[0].position[0] if hit else -222.
    gap=distance_to_aperture(yy.ravel(),zz.ravel()).reshape(yy.shape)
    wet=weights(yy,zz,source,chart,width)
    localdx=(chart(yy,zz)-source)*wet*fade(1.3,4.7,gap)
    # One axial displacement for each entire pair of sheets. The low-pass here
    # resolves the true oblique rim rather than transferring an isolated hit at a step.
    mapped=gaussian_filter(localdx,1.35/.45,mode='nearest')
    mapped-=mapped[len(g1)//2][None,:]*np.exp(-(yy/8.)**2)*fade(164.6,166.,zz)
    mapped*=fade(.0,.48,wet)*fade(.5,3.4,gap)
    q=local[:,1:];get=lambda a:RegularGridInterpolator((g1,g2),a,bounds_error=False,fill_value=0)(q)
    dx=get(mapped);first=get(source);x,y,z=local.T
    dx*=1-fade(2.8,14.+3*np.maximum(dx,0),x-first)
    # Only the actual projected socket clamps the key and its rear shoulder.
    # On the exposed sheet use the guide itself. Smoothing a displacement alone
    # retains the original sharp change of normal on the sides of the bridge.
    tri=local[f];area=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    n=np.zeros_like(local)
    for j in range(3):np.add.at(n,f[:,j],area)
    n/=np.maximum(1.e-12,np.linalg.norm(n,axis=1)[:,None])
    ids=np.flatnonzero((abs(y)<34)&(z>145.7)&(z<198.1)&(x<-234)&(n[:,0]<-.05))
    for i in ids:
        a,b=y[i],z[i]
        hh=mask.ray_cast([-340,a+.00005,b+.00004],[-215,a+.00005,b+.00004])
        if not hh:continue
        front=hh[0].position[0]
        if abs(front-x[i])>.16:continue
        g=distance_to_aperture(np.array([a]),np.array([b]))[0]
        w=weights(a,b,front,chart,width)*fade(.7,3.5,g)
        surface=fade(.06,.31,-n[i,0])*fade(.08,.84,w)*(1-fade(20.,26.,abs(a)))
        exact=(chart(a,b)-x[i])*w
        dx[i]+=surface*(exact-dx[i])
    dx*=1-(1-fade(.22,1.35,abs(y)))*fade(165.4,167.,z)
    dest=orig+np.outer(dx,TO_WORLD[:,0])
    return M(mf.Mesh(dest.astype('f'),f.astype('uint32')))
