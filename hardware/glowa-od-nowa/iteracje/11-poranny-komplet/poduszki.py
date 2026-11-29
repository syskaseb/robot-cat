"""Paired convex pad sections and a smaller chin, in an oblique orthonormal frame (mm)."""
from pathlib import Path
import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
import manifold3d as mf

ORIGIN=np.array([-283.,0.,129.])
NORMAL=np.array([-.8,0.,-.6])
TANGENT=np.array([-.6,0.,.8])

def ease(x):
    x=np.clip(x,0,1)
    return x*x*x*(10+x*(-15+6*x))

def measure(v,f):
    mesh=mf.Manifold(mf.Mesh(v.astype('f'),f.astype('uint32')))
    ts=np.arange(-37,29,1.);ys=np.arange(0,45,1.);surface=np.empty((len(ts),len(ys)))
    for i,t in enumerate(ts):
        for j,y in enumerate(ys):
            p=ORIGIN+t*TANGENT+[0,y,0]
            hits=mesh.ray_cast(p+72*NORMAL,p-78*NORMAL)
            surface[i,j]=np.dot(hits[0].position-p,NORMAL) if hits else -60.
    # One-millimetre sampling of the actual donor skin, mirrored at the midplane.
    return RectBivariateSpline(ts,ys,gaussian_filter(surface,.70))

def shape(vertices,chart):
    v=vertices.astype(float)
    t=(v-ORIGIN)@TANGENT;s=(v-ORIGIN)@NORMAL;y=abs(v[:,1]);z=v[:,2]
    skin=chart.ev(t.clip(-37,28),y.clip(0,44))
    from prowadnice import panel
    target=panel(chart).ev(t.clip(-26,26),y.clip(0,42))
    lateral=ease((42-y)/8)
    ends=ease((t+28)/9)*ease((26-t)/8)
    # Carry the inner skin under the displacement; the continuous map fades
    # deeper inside the head and ends below the actual keyed nose seating.
    weight=lateral*ends*ease((s-skin+34)/25)*ease((146.25-z)/9.)
    delta=(target-skin)*weight
    vv=v+delta[:,None]*NORMAL
    # The back of the small chin sweeps forward under the inner ends of the pads.
    # Slide this lower section along X; keep both rotating shoulders and socket free.
    sweep=ease((v[:,0]+291.)/14.)*ease((-232.-v[:,0])/22.)
    vv[:,0]-=4.4*sweep*ease((30.-y)/14.)*ease((145.-z)/15.)
    # Raise the floor of the chin over the established rear envelope only.
    lift=2.8*ease((v[:,0]+289)/29)*ease((-209-v[:,0])/26)*ease((30-y)/20)*ease((133.-z)/15)
    vv[:,2]+=lift
    # Roll the medial underside up into its shorter, forward-swept chin.
    reach=18.+9.*ease((v[:,0]+288.)/14.)
    roll=1.75*ease((reach-y)/12.)
    vv[:,2]+=roll*ease((144.-z)/11.)*ease((v[:,0]+306.)/12.)*ease((-241.-v[:,0])/18.)
    # Carry additional stock on the cavity side of the changing contact.
    depth=skin-s
    lining=ease((depth-.75)/1.45)*ease((18.-depth)/8.)
    lining*=ease((143.-z)/9.)*ease((t+23.)/10.)*ease((19.-t)/9.)*ease((33.-y)/11.)
    vv-=1.45*lining[:,None]*NORMAL
    return vv

if __name__=='__main__':
    import sys
    from powierzchnia import finish
    base,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True)
    from siatka import refine
    a=np.load(base/'Maska.npz')
    v,f=refine(a['v'],a['f'])
    vv,ff=finish(shape(v,measure(a['v'],a['f'])),f,'Maska')
    np.savez_compressed(out/'Maska.npz',v=vv,f=ff)
