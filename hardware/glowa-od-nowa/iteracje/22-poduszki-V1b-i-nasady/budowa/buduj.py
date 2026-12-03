"""Adaptive conforming triangulation of both locally mapped shells."""
from pathlib import Path
import numpy as np,sys
from nasady import rear,medial
from skron import temples
from podzial import intersections,refine,rgba
from mesh_core import readmesh

def construct(source,out,native,name,mapping):
    a=np.load(source/(name+'.npz'))
    v=a['v'].astype(float);f=a['f'].copy();parents=np.arange(len(f))
    colors=rgba(native,name)
    for it in range(12):
        q=mapping(v).astype('f')
        h=intersections(q,f)
        print(name,it,len(h),len(f),flush=True)
        if not len(h):break
        affected=f[np.unique(h)]
        edges=np.unique(np.sort(np.vstack((affected[:,[0,1]],affected[:,[1,2]],affected[:,[2,0]])),axis=1),axis=0)
        error=np.linalg.norm(mapping(v[edges].mean(1))-q[edges].astype(float).mean(1),axis=1)
        selected=edges[error>max(.000008,.08*error.max())]
        if not len(selected):raise ValueError((name,h[:3],error.max()))
        v,f,parents=refine(v,f,parents,selected)
    else:raise ValueError('persistent intersecting geometry')
    np.savez_compressed(out/(name+'.npz'),v=q,f=f)
    np.save(out/(name+'-rgba.npy'),colors[parents])
    np.savez_compressed(out.parent/(name+'-podzial.npz'),v=v.astype('f'),f=f,parents=parents)
def run(old,prior,old_doc,p_doc,out):
    out.mkdir(exist_ok=True,parents=True)
    construct(old,out,old_doc,'Maska',temples)
    m=readmesh(prior/'Potylica.npz')
    construct(prior,out,p_doc,'Potylica',lambda v:medial(rear(v,m)))
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
