"""Read the unsimplified native meshes at the limiting mechanical poses."""
from pathlib import Path
import json,sys
from mesh_core import readmesh
from neck_fit import joint,inv
from head_parts import transform
def run(src,read,out):
    yoke=readmesh(read/'Oslona_Yaw.npz');fixed=readmesh(src/'D20_F0_Open_Adapter.npz');head=readmesh(read/'Potylica.npz');collar=readmesh(read/'Kolnierz_staly.npz')
    original=readmesh(src/'Ola_Neck_Sleeve.npz')
    vals=[]
    for y in (-10,0):
        r,t=joint(y,0);c=transform(yoke,r,t)^fixed
        vals.append(dict(a='Oslona_Yaw',b='D20_F0_Open_Adapter',yaw=y,pitch=0,mm3=float(c.volume()),oryginalna_tuleja_mm3=float((transform(original,r,t)^fixed).volume())))
    c=head^inv(collar,20,-10);vals.append(dict(a='Potylica',b='Kolnierz_staly',yaw=20,pitch=-10,mm3=float(c.volume())))
    out.write_text(json.dumps(vals,indent=2),encoding='utf8');print(vals,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))


