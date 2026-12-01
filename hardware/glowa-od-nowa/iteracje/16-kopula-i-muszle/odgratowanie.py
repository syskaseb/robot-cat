"""Remove slivers left by the two upper seam booleans. Geometry tolerance in mm."""
from pathlib import Path
import numpy as np,sys
from loft import mesh

def clean(folder,n):
    file=folder/(n+'-gora.npz')
    with np.load(file) as a:
        v,f=a['v'],a['f']
    m=mesh(v,f).simplify(.003 if n=='Maska' else .008)
    a=m.to_mesh()
    assert m.num_tri()>0 and len(m.decompose())==1
    np.savez_compressed(file,v=a.vert_properties[:,:3],f=a.tri_verts)

if __name__=='__main__':clean(Path(sys.argv[1]),sys.argv[2])
