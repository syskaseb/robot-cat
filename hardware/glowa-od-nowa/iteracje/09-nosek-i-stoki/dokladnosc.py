"""Validate the same Boolean mesh in world and float32 plate coordinates."""
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial.transform import Rotation
from mesh_core import readmesh,export
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def regularize(path):
    rotation=Rotation.from_euler('xyz',(0,90,0),degrees=True).as_matrix()
    for eps in (.0009,.0018,.0035,.005):
        manifold=readmesh(path).as_original()
        export(manifold.set_tolerance(eps/2).simplify(eps),path)
        m=trimesh.load_mesh(path,process=True)
        coords=m.vertices@rotation.T
        shift=np.r_[128-(coords[:,:2].max(0)+coords[:,:2].min(0))/2,-coords[:,2].min()]
        def healthy(v):
            t=trimesh.Trimesh(v.astype('f'),m.faces,process=True)
            f=t.faces;keep=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
            t.update_faces(keep);t.remove_unreferenced_vertices()
            surface=mn.meshFromFacesVerts(t.faces.astype('i'),t.vertices.astype('f'))
            return t.is_watertight and t.is_winding_consistent and t.body_count==1 and not len(mr.findSelfCollidingTriangles(surface))
        if healthy(m.vertices) and healthy(coords+shift):return
    raise ValueError('Siatka po orientacji na stole')
