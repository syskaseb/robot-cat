from pathlib import Path
import numpy as np,sys,json
from mesh_core import readmesh
SOURCE={'front':[(373.,684.),(912.,684.)],'skos':[(947.,363.),(1090.,341.)]}
TARGET={'front':[(270.,425.),(489.,425.)],'skos':[(330.,442.),(508.7,423.)]}
def register(uv,pose):
    def pair(points):
        a,b=[complex(*p) for p in points];return a,b-a
    a,u=pair(SOURCE[pose]);b,v=pair(TARGET[pose]);t=(complex(*uv)-a)*v/u+b;return np.array([t.real,t.imag])
def axes(pose):
    d=np.array([-1.,0.,0.] if pose=='front' else [-.8,.58,.155]);d/=np.linalg.norm(d)
    rt=np.cross([0,0,1.],d);rt/=np.linalg.norm(rt);up=np.cross(d,rt)
    return rt,up,d
def hit(body,uv,pose):
    r,u,d=axes(pose);p=np.array([-228.,0.,209.])+(r*(uv[0]-380)+u*(370-uv[1]))*(260/740)
    h=body.ray_cast(p+220*d,p-220*d)
    if h:return np.array(h[0].position),np.array(h[0].normal)
def proj(p,pose):
    r,u,d=axes(pose);a=np.asarray(p)-[-228.,0,209.]
    return np.array([380+a@r*740/260,370-a@u*740/260])
