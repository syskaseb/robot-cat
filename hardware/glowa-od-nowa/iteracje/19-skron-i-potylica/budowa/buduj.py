from pathlib import Path
import shutil,sys,numpy as np
from mesh_core import readmesh
from skron import neck,carrier
from jarzmo_fan import repair
from przelot import passage
from kanal import cut
from szerokosc import corrected
import podzial

def build(base,pre,out,src):
    podzial.run(base,out,src,corrected)
    a=np.load(base/'Jarzmo.npz');v,f=carrier(a['v'],a['f'])
    np.savez_compressed(out/'Jarzmo.npz',v=repair(v,f),f=f)
    p=base/'Potylica.npz';a=np.load(p)
    np.savez_compressed(pre/p.name,v=neck(a['v'],readmesh(p)).astype('f'),f=a['f'])
    shutil.copyfile(base/'Oslona_Yaw.npz',pre/'Oslona_Yaw.npz')
    passage(pre,pre);cut(pre,pre,out,src)
if __name__=='__main__':build(*map(Path,sys.argv[1:5]))
