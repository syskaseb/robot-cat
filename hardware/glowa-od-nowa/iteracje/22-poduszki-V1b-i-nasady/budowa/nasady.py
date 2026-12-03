"""Paired pinna meridians and radial sections of the P occiput. Units mm."""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline,RectBivariateSpline
from mesh_core import readmesh
import sys

def ease(t):
    t=np.clip(t,0.,1.)
    return t**3*(10.+t*(-15.+6.*t))

def dome(x,s):
    return 263.7-.00755*s*s-(.01155+.0009/(1.+np.exp(np.clip((x+193.)/8.,-30,30))))*(x+193.)**2

def medial(v):
    x,y,z=v.T
    s=abs(y)
    # Centre of the P crest in horizontal sections across the medial wing.
    ys=[19,23,26,29,32,35,38,42,46,50,54,60]
    xs=[-193,-193,-190.6,-186.9,-182.8,-180.6,-180.2,-181.3,-184.1,-185.7,-187.6,-190.]
    zs=[260.9,259.7,260.5,262.35,263.75,265.45,268.35,271.5,274.65,277.55,280.3,283.5]
    station=np.clip(s,ys[0],ys[-1])
    oldx=CubicSpline(ys,xs,bc_type='natural')(station)
    oldz=CubicSpline(ys,zs,bc_type='natural')(station)
    # A single quadratic medial rail descends onto the fixed crown.
    # Sections carry both the curved front of the rim and the open bowl.
    t=station-26.
    guide_x=-185.7-.075*t-.00215*t*t
    guide_z=255.9+1.15*t-.0091*t*t
    w=ease((s-16.)/8.)*ease((59.-s)/13.)*ease((z-246.)/9.)
    w*=ease((x+214.)/17.)*ease((-161.-x)/17.)
    w*=ease((z-dome(x,s)+4.)/9.)
    ns=s+2.7*w
    nx=x+w*(guide_x-oldx)
    new_height=guide_z-dome(guide_x,station+2.7)
    old_height=oldz-dome(oldx,station)
    # A buried foot meets the continuous dome. Keep a positive section
    # scale all the way through its two skins at the end of the rail.
    ratio=np.clip(new_height/np.maximum(old_height,1.0),.57,1.12)
    q=v.copy()
    q[:,0]=nx
    q[:,1]=np.sign(y)*ns
    q[:,2]=dome(nx,ns)+(z-dome(x,s))*(1.+w*(ratio-1.))
    return q

from functools import lru_cache

@lru_cache(maxsize=1)
def rear_chart(m):
    origin=-214.
    aa=np.arange(29.,70.01,.5)
    zz=np.arange(202.,235.01,.75)
    radii=np.empty((len(aa),len(zz)))
    for i,a in enumerate(np.deg2rad(aa)):
        d=np.array([np.cos(a),np.sin(a),0])
        for j,h in enumerate(zz):
            c=np.array([origin,0.,h])
            hit=m.ray_cast(c+125*d,c+28*d)[0]
            radii[i,j]=np.linalg.norm(hit.position-c)
    t=((aa-aa[0])/(aa[-1]-aa[0]))[:,None]
    g0=(radii[3]-radii[0])*(aa[-1]-aa[0])/1.5
    g1=(radii[-1]-radii[-4])*(aa[-1]-aa[0])/1.5
    # Fair the exterior corner between the shoulder of the central cap
    # and the standing outer ear. A Hermite section follows both flanks.
    target=(2*t**3-3*t*t+1)*radii[0]+(-2*t**3+3*t*t)*radii[-1]
    target+=(t**3-2*t*t+t)*g0+(t**3-t*t)*g1
    # Suppress sub-facet texture in the measured chart, which also spans
    # the return onto the rear skin. The original triangulation is retained.
    from scipy.ndimage import gaussian_filter
    field=RectBivariateSpline(aa,zz,gaussian_filter(target-radii,(2.3,1.7)))
    return field

def rear(v,m):
    x,y,z=v.T
    origin=-214.
    radius=np.hypot(x-origin,y)
    angle=np.rad2deg(np.arctan2(abs(y),x-origin))
    aa=np.arange(29.,70.01,.5)
    zz=np.arange(202.,235.01,.75)
    field=rear_chart(m)
    w=ease((angle-aa[0])/5.)*ease((aa[-1]-angle)/5.)
    w*=ease((z-202.)/8.)*ease((235.-z)/7.)*ease((radius-51.)/17.)
    dr=.91*w*field.ev(np.clip(angle,aa[0],aa[-1]),np.clip(z,zz[0],zz[-1]))
    q=v.copy()
    q[:,0]+=(x-origin)*dr/np.maximum(radius,1.)
    q[:,1]+=y*dr/np.maximum(radius,1.)
    return q

def run(base,out):
    a=np.load(base/'Potylica.npz')
    q=medial(rear(a['v'].astype(float),readmesh(base/'Potylica.npz')))
    np.savez_compressed(out/'Potylica.npz',v=q.astype('f'),f=a['f'])
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
