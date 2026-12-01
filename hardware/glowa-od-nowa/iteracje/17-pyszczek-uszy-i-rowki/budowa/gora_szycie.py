from pathlib import Path
import sys,numpy as np
from loft import mesh
import muszla,polaczenie,wspolny_powrot
def run(work,original,modified,donor,native,out):
    for n,t in [('Maska',.003),('Potylica',.008)]:
        path=work/(n+'-gora.npz')
        with np.load(path) as a:m=mesh(a['v'],a['f']).simplify(t)
        a=m.to_mesh();np.savez_compressed(path,v=a.vert_properties[:,:3],f=a.tri_verts)
    muszla.surfaces=wspolny_powrot.surfaces
    polaczenie.run(work,original,modified,donor,native,out)
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
