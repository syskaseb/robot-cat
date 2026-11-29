"""Move the lateral pitch-cover split forward and loft the return onto the yaw sleeve."""
from pathlib import Path
import sys
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from mesh_core import readmesh,export
from powrot import liner
from podzial import prepare

def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t**3*(10+t*(-15+6*t))

def coordinates(v,name='Potylica'):
    if name!='Potylica':return v.copy()
    x,y,z=v.T
    side=np.abs(y)
    keep_drive_lands=1-ease(-162.,-148.,x)*ease(24.,45.,-y)
    advance=ease(-200.8,-173.,x)*(1-ease(-151.,-122.,x))*ease(99,118,z)*(1-ease(144,152,z))*ease(16.,66.,side)
    levels=[95,109,121,127.67,131.32,134.97,138.61,146.8,151.6]
    turn=[0,3.2,10.5,11.4,8.7,5.8,3.1,.4,0]
    d=PchipInterpolator(levels,turn)(np.clip(z,levels[0],levels[-1]))
    run=ease(-200.8,-183.,x)*(1-ease(-150.,-125.,x))*ease(12.,64.,side)
    return np.column_stack((x-12*advance*keep_drive_lands,y-np.sign(y)*d*run*keep_drive_lands,z))

def build(src,out):
    from material import carry
    out.mkdir(exist_ok=True,parents=True)
    with np.load(src/'Potylica.npz') as d:v,f=prepare(d['v'],d['f'])
    q=carry(v,f,coordinates(v))
    trimesh.Trimesh(q,f,process=False).export(out/'Potylica.stl')
    # Retain the complete existing sleeve and the load path. The returning
    # flank joins its own wall along the rear rail and the lower cross rib.
    s=readmesh(src/'Oslona_Yaw.npz')+liner()
    shells=sorted(s.decompose(),key=lambda a:a.volume(),reverse=True)
    for cavity in shells[1:]:
        lo,hi=np.reshape(cavity.bounding_box(),(2,3))
        if not(-1<cavity.volume()<0 and np.all(lo>[-157,-64,108]) and np.all(hi<[-151,-53,114])):
            raise ValueError(('Unexpected shell',cavity.volume(),lo,hi))
    export(shells[0],out/'Oslona_Yaw.stl')
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
