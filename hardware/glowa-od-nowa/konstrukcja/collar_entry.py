"""Open the fixed collar in its actual vertical installation direction.
The source's flexible engagements on the lower body panel remain as modelled."""
from pathlib import Path
import sys,json,numpy as np
from mesh_core import readmesh,box,M
from joint_space import raster,empty,shell_volume
from export_closed import written

def run(src,parts,space):
    fixed=empty()
    for n in json.loads((parts/'grodz.json').read_text())['chronione']:
        if n.startswith(('PITCH_','Pitch688','D19D_Yaw','MG92B_Head_pitch','YAW_ROTATING','YAW_HORN','YAW_SHAFT','YAW_FACTORY')):continue
        try:s=readmesh(src/(n+'.npz'))
        except ValueError:s=M.hull_points(np.load(src/(n+'.npz'))['v'])
        fixed|=raster(s)
    draw=np.maximum.accumulate(fixed[::-1],axis=0)[::-1].copy()
    path=space/'wejscie-pionowe.stl';shell_volume(draw,1.9,path)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
