"""Close the rotating neck shroud down to its existing sill. The old shroud
had a roof and mounting rails with completely open sides. A continuous inner
return bridges them. Protect the actual pitch sweep, stationary mounting
stock and cable corridor in the yaw frame."""
from pathlib import Path
import sys,json,numpy as np,manifold3d as mf
from mesh_core import M,readmesh,box,export
from joint_space import raster,sweep,shell_volume,empty
from moving_space import outward
from front_guard import save
from neck_fit import joint
from head_parts import transform
from cable import sample,band

def run(src,head,base,swept):
    sleeve=readmesh(base/'Oslona_Yaw.stl')
    hull=sleeve.hull()
    center=np.array([-106.,0.,154.])
    # Tangent facets span the existing roof and lower rib, just inside the
    # unchanged outer perimeter. Scale about the actual installed centre.
    hull=hull.translate(-center).scale([.993,.994,.994]).translate(center)
    inner=hull.translate(-center).scale([.952,.964,.934]).translate(center)
    wall=hull-inner
    fixed=empty();yaw=empty()
    static_old=readmesh(src/'Ola_Fore_Collar.npz');oldstock=json.loads((base/'grodz.json').read_text())['chronione']
    for n in oldstock:
        if n.startswith(('PITCH_','Pitch688','D19D_Yaw','MG92B_Head_pitch','YAW_ROTATING','YAW_HORN','YAW_SHAFT','YAW_FACTORY')):continue
        try:q=readmesh(src/(n+'.npz'))
        except ValueError:q=M.hull_points(np.load(src/(n+'.npz'))['v'])
        fixed|=raster(q)
    # Interface is designed jointly. Keep the four fixed mounting lands; the
    # outer fixed opening will be trimmed to the new shroud afterwards.
    fixed|=raster(static_old^box([-40,-120,65],[40,120,228]))
    yaw_space=sweep(fixed,'yaw')
    # Internal moving hardware lives inside the sleeve, plus the electronics
    # cable channel and its space for the full tilt.
    for n in oldstock:
        if n.startswith(('PITCH_','Pitch688','D19D_Yaw','MG92B_Head_pitch','YAW_ROTATING','YAW_HORN','YAW_SHAFT','YAW_FACTORY')):
            yaw_space|=raster(readmesh(src/(n+'.npz')))
    head_occ=raster(readmesh(head/'Potylica.stl'))|raster(readmesh(head/'Maska.stl'))|raster(readmesh(head/'Jarzmo.stl'))
    yaw_space|=outward(head_occ,'pitch')
    for y in [-20,-10,0,10,20]:
        for p in [-10,-5,0,5,10]:
            x,w,n,_=sample(y,p);R,t=joint(y,0)
            yaw_space|=raster(transform(band(x,w,n),R.T,-R.T@t))
    shell_volume(yaw_space,2.3,swept/'tor-w-fartuchu.stl')
    clear=readmesh(swept/'tor-w-fartuchu.stl')
    wall=wall-clear-readmesh(swept/'tof-yaw.stl')
    full=sleeve+wall
    save(full,base/'Oslona_Yaw.stl')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))

