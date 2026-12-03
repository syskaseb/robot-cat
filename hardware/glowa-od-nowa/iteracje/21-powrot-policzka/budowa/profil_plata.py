"""One convex sagittal meridian over the complete whisker pad on each side.

The datum plane follows the fixed nose socket and the window below each
optical seat. In every section a broad hyperbolic arc turns continuously
towards the chin. Y and Z, including both frontal oval guides, are invariant.
"""
import numpy as np
from luki import ease

def corrected(v):
    x,y,z=v.astype(float).T
    # Across the front the start of the curve follows the lower nose corner
    # towards the cheek. Its rear return is below the actual sliding keeper.
    side=y*y/(y*y+17.5**2)
    datum=153.6+22.*side*ease((-254.-x)/32.)
    h=np.maximum(datum-z,0.)
    # One section has constant-sign curvature R² / (R²+h²)^(3/2).
    # At h=0 it joins the existing face horizontally. In the first 4 mm
    # the added slope grows by only 0.083, rather than a full linear rake.
    radius=48.
    retreat=np.hypot(radius,h)-radius
    q=v.astype(float).copy()
    q[:,0]=x+ease((-243.-x)/62.)*retreat
    return q

def build(source,out,native):
    from podzial import intersections,refine,rgba
    a=np.load(source/'Maska.npz');v=a['v'].astype(float);f=a['f'].copy()
    parent=np.arange(len(f));colors=rgba(native,'Maska')
    for iteration in range(10):
        q=corrected(v).astype('f');pairs=intersections(q,f)
        print(iteration,'pary',len(pairs),flush=True)
        if not len(pairs):break
        affected=f[np.unique(pairs)]
        edges=np.unique(np.sort(np.vstack((affected[:,[0,1]],affected[:,[1,2]],affected[:,[2,0]])),axis=1),axis=0)
        err=np.linalg.norm(corrected(v[edges].mean(1))-q[edges].astype(float).mean(1),axis=1)
        cuts=edges[err>max(.000025,float(err.max())*.15)]
        if not len(cuts):raise ValueError(('wspolplaszczyznowe',pairs[:5]))
        v,f,parent=refine(v,f,parent,cuts)
    else:raise ValueError('Niedomkniete lokalne podzialy krawedzi')
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'Maska.npz',v=q,f=f)
    np.save(out/'Maska-rgba.npy',colors[parent])

if __name__=='__main__':
    from pathlib import Path
    import sys
    build(*map(Path,sys.argv[1:4]))
