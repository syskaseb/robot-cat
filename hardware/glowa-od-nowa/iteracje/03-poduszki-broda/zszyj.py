"""Weld single-precision duplicate cut vertices on the two trim planes only."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import trimesh
from pathlib import Path
import sys

def weld(mesh_path):
    m=trimesh.load_mesh(mesh_path,process=True)
    v=np.asarray(m.vertices);f=m.faces
    seam=np.flatnonzero((abs(v[:,2]-166.8)<.00011)|(abs(v[:,0]+226.)<.00011))
    pairs=cKDTree(v[seam]).query_pairs(.00009,output_type='ndarray')
    graph=coo_matrix((np.ones(len(pairs)),pairs.T),shape=(len(seam),len(seam)))
    _,labels=connected_components(graph,directed=False)
    r=np.full(labels.max()+1,len(v),int)
    np.minimum.at(r,labels,seam)
    rep=np.arange(len(v));rep[seam]=r[labels]
    tri=rep[f];good=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])
    tri=tri[good]
    # A double-sided zero-width remnant cancels when the slit collapses.
    _,which,count=np.unique(np.sort(tri,axis=1),axis=0,return_inverse=True,return_counts=True)
    tri=tri[count[which]==1]
    s=trimesh.Trimesh(v,tri,process=False);s.remove_unreferenced_vertices()
    if not (s.is_watertight and s.is_winding_consistent and s.body_count==1):
        raise ValueError(('Spójność spoiny',len(pairs),s.is_watertight,s.is_winding_consistent,s.body_count))
    print('Zszyte pary wierzchołków i usunięte trójkąty',len(pairs),len(f)-len(tri),flush=True)
    s.export(mesh_path)
if __name__=='__main__':weld(Path(sys.argv[1]))
