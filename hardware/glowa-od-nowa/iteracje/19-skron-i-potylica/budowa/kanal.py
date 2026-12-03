"""Extend the existing cable entry in two protective shells. All holes and
bearing lands are kept. Assign the donor finish to its unchanged facets.
"""
from pathlib import Path
import numpy as np
from mesh_core import readmesh
from podzial import intersections,rgba
from scipy.spatial import cKDTree
def cut(base,passage,out,src):
    for name in ['Potylica','Oslona_Yaw']:
        old=np.load(base/(name+'.npz'));m=readmesh(base/(name+'.npz'))
        c=readmesh(passage/(name+'-przejscie.npz'))
        b=m-c;pieces=b.decompose()
        print(name,'components',[(p.volume(),p.num_tri()) for p in pieces],flush=True)
        if len(pieces)!=1:raise ValueError(name)
        data=b.to_mesh();v=data.vert_properties[:,:3].copy();f=data.tri_verts.copy()
        pairs=intersections(v,f);print('collisions',len(pairs),pairs[:8],flush=True)
        np.savez_compressed(out/(name+'.npz'),v=v,f=f)
        if name=='Potylica':
            color=rgba(src,name);p=old['v'][old['f']].mean(1)
            dist,i=cKDTree(p).query(v[f].mean(1))
            dst=color[i].copy()
            # New cut faces are in the graphite interior of the occiput.
            dst[dist>.001]=color[np.flatnonzero((p[:,0]>-168)&(p[:,0]<-160)&(np.abs(p[:,1])<10)&(p[:,2]>206)&(p[:,2]<211))[0]]
            np.save(out/(name+'-rgba.npy'),dst)
if __name__=='__main__':
    import sys
    cut(*map(Path,sys.argv[1:5]))
