"""Build the common real head/loom sweep on the fixed side of the joint."""
from pathlib import Path
import json,sys,numpy as np
from scipy.ndimage import distance_transform_edt
from joint_space import empty,raster,to_frame,shell_volume,ORIGIN,STEP,SHAPE
from neck_fit import joint
from head_parts import transform
from mesh_core import readmesh,box
from tof_route import pieces

def outward(q,which):
    allq=q.copy()
    for angle in (range(-20,21,2) if which=='yaw' else range(-10,11,2)):
        if angle:
            rot,t=joint(angle,0) if which=='yaw' else joint(0,angle)
            allq|=to_frame(q,rot.T,-rot.T@t)
    return allq

def run(src,parts,data,out):
    out.mkdir(exist_ok=True,parents=True)
    c=empty();y=empty();p=empty();head_wire=empty()
    for yaw,pit,group in pieces(src,data):
        for wire in group:
            c|=raster(wire)
            for dest,(rot,t) in [(y,joint(yaw,0)),(p,joint(yaw,pit))]:
                dest|=raster(transform(wire,rot.T,-rot.T@t))
    shell_volume(c,2.2,out/'tof-stale.stl')
    shell_volume(y,2.5,out/'tof-yaw.stl');shell_volume(p,2.5,out/'tof-pitch.stl')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
