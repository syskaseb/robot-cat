from pathlib import Path
import numpy as np, manifold3d as mf, sys
def solid(path):
    a=np.load(path)
    return mf.Manifold(mf.Mesh(a['v'].astype('f'),a['f'].astype('uint32')))
