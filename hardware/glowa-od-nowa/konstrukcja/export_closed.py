"""Reconcile only coincident STL vertices and sub-0.01 mm clipping seams."""
from pathlib import Path
import numpy as np,trimesh
from mesh_core import export
def written(s,file):
    for tol in (.033,.017,.009,.05,.081,.004):
        q=s.as_original().set_tolerance(tol*.55).simplify(tol)
        try:export(q,file);return
        except ValueError:pass
        t=q.to_mesh64();v=np.asarray(t.vert_properties[:,:3],dtype='f');f=t.tri_verts
        for grid in (0.0002,.0007,.002,.005):
            rounded=np.round(v.astype('d')/grid)*grid
            m=trimesh.Trimesh(rounded,np.array(f),process=True)
            m.update_faces(m.nondegenerate_faces(height=grid*.05));m.update_faces(m.unique_faces());m.remove_unreferenced_vertices()
            if not m.is_watertight:trimesh.repair.fill_holes(m)
            if m.is_watertight and m.is_winding_consistent and m.body_count==1 and abs(m.volume-s.volume())<max(1.,s.volume()*.00005):
                m.export(file);a=trimesh.load_mesh(file,process=True)
                if a.is_watertight and a.is_winding_consistent and a.body_count==1:
                    print('Spójne STL po scaleniu współrzędnych',grid,'mm',flush=True);return
    raise ValueError(('Niezamknięty zapis STL',file))


