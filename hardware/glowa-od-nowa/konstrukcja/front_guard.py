"""Occupied space for the fixed neck wall; shared ToF passage through the carrier and yaw shield."""
from pathlib import Path
import sys,shutil,json
import numpy as np,manifold3d as mf
from mesh_core import readmesh,export,box,M
from joint_space import raster,shell_volume,empty
from moving_space import outward
from cable import sample,band

def save(part,file):
    solids=sorted(part.decompose(),key=lambda s:-s.volume())
    print(file.stem,'components',[(round(s.volume(),1),np.round(s.bounding_box(),1).tolist()) for s in solids[:5]],flush=True)
    for tol in (.033,.017,.009,.050):
        try:export(solids[0].set_tolerance(tol*.5).simplify(tol),file);break
        except ValueError:continue
    else:raise ValueError(file)

def run(src,parts,sweep,out):
    out.mkdir(parents=True,exist_ok=True)
    for f in parts.glob('*.stl'):
        if f.stem not in ('Jarzmo','Oslona_Yaw'):shutil.copyfile(f,out/f.name)
    fixed=empty();yaw=empty();selected=[]
    skip=('D21_','D22_Back','D22_Root','D22_FFC','Ola_','F19_Field','strefy','D20_POST_Aft')
    for f in sorted(src.glob('*.npz')):
        n=f.stem
        if n.startswith(skip) or n.endswith('-solids'):continue
        with np.load(f) as data:
            if 'v' not in data:continue
            pts=data['v'];l=pts.min(0);h=pts.max(0)
        if any(h<[-183,-111,73]) or any(l>[-75,111,220]):continue
        try:s=readmesh(f)
        except ValueError:s=M.hull_points(pts)
        isyaw=n.startswith(('PITCH_','Pitch688','D19D_Yaw','MG92B_Head_pitch','YAW_ROTATING','YAW_HORN','YAW_SHAFT','YAW_FACTORY'))
        if isyaw:yaw|=raster(s)
        else:fixed|=raster(s)
        selected.append(n)
    # CSI occupies real width, including the two registered connections.
    for y in [-20,-10,0,10,20]:
        for p in [-10,-5,0,5,10]:
            x,w,n,_=sample(y,p);fixed|=raster(band(x,w,n))
    tool=sweep/'strefa-w-grodzi.stl'
    shell_volume(fixed|outward(yaw,'yaw'),1.9,tool)
    save(readmesh(parts/'Oslona_Yaw.stl')-readmesh(sweep/'tof-yaw.stl'),out/'Oslona_Yaw.stl')
    where=box([-223.,-46.,180.],[-203.,-23.,196.])
    save(readmesh(parts/'Jarzmo.stl')-(where^readmesh(sweep/'tof-pitch.stl')),out/'Jarzmo.stl')
    (out/'grodz.json').write_text(json.dumps(dict(chronione=selected,skan_katowy_stopnie=2),indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))

