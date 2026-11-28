"""Close the full stationary aperture from its upper to its lower real shell.
A backed recess follows the swept moving assembly. The material at the bottom
of that recess is retained wherever the installed fixed stock leaves room."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from moving_space import outward
from joint_space import raster,empty,ORIGIN,STEP
from mesh_core import readmesh,box,export,clean
from mesh_core import contour
from layout_parts import placements
from front_guard import save
def run(src,parts,space):
    old=readmesh(src/'Ola_Fore_Collar.npz');low=readmesh(src/'D24_FrontLowerShroud.npz')
    # One external ruled skin spans the upper and lower body-shell perimeters.
    # Do not extend a new face aft over the torso.
    zone=box([-195.,-115.,71.25],[-77.,115.,214.])
    upper=(old+low).hull().translate([84.,0.,-145.]).scale([1.002,1.002,1.002]).translate([-84.,0.,145.])
    inner=upper.translate([84.,0.,-145.]).scale([.969,.972,.966]).translate([-84.,0.,145.])
    skin=(upper-inner)^zone
    src_m=json.loads((src/'manifest.json').read_text())
    head=empty()
    for n in ['Maska','Potylica','Jarzmo']:head|=raster(readmesh(parts/(n+'.stl')))
    for n,b in placements(src_m).items():
        if n.startswith(('D22_Root_','D22_Back_')):
            head|=raster(readmesh(src/(n+'.npz')).transform(b))
    moving=outward(outward(head,'pitch'),'yaw')|outward(raster(readmesh(parts/'Oslona_Yaw.stl')),'yaw')
    # A smooth distance to the common swept volume creates a backed
    # recess; simply trimming a pre-hollowed panel would leave a through-hole.
    ed=distance_transform_edt(~moving.astype(bool)).astype('f')*STEP
    smooth=gaussian_filter(ed,1.10)
    def tool(r):
        field=r-smooth
        field[[0,-1],:,:]=-1;field[:,[0,-1],:]=-1;field[:,:,[0,-1]]=-1
        for lv in (.0137,-.0091,.0271):
            try:return contour(field,ORIGIN,STEP,level=lv,reduce=.54)
            except ValueError:pass
        raise ValueError('Powierzchnia gniazda')
    outside=tool(2.95);back=tool(5.85)
    volume=upper^zone
    # Keep the deepest return attached to the main wall. The insertion
    # direction for the fixed part is addressed separately in the fit check.
    ret=(back^volume)-outside
    free=readmesh(space/'strefa-w-grodzi.stl');tof=readmesh(space/'tof-stale.stl')
    addition=((skin+ret)-outside)-free-tof-readmesh(space/'wejscie-pionowe.stl')
    assembly=(old-outside-tof)+addition
    from export_closed import written
    written(max(assembly.decompose(),key=lambda m:m.volume()),parts/'Kolnierz_staly.stl')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))



