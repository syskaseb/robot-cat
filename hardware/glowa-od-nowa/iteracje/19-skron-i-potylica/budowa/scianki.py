"""Paired first intersections through the actual shell wall at fixed Y,Z stations.
The wall length follows the inward normal to the first actual triangle.
A rear support reached through a void is excluded by starting inside the face."""
from pathlib import Path
import numpy as np,json
from mesh_core import readmesh
def test(path):
    part=readmesh(path/'Maska.npz');a=part.to_mesh();tri=a.vert_properties[:,:3][a.tri_verts].astype(float)
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);d=np.linalg.norm(normals,axis=1);normals/=np.maximum(d,1.e-12)[:,None]
    data=[]
    for z in [135.,140.,145.,149.,152.,156.,160.,164.,168.]:
        for y in [12.,16.,20.,24.,28.,32.,36.,40.,44.,48.,52.,56.]:
            for s in [-1,1]:
                h=part.ray_cast([-380.,s*y,z],[-190.,s*y,z])
                if not h:continue
                hit=h[0];pt=np.array(hit.position);n=normals[hit.face_id]
                if n[0]>=-.08:continue
                inward=-n;begin=pt+inward*.004
                opposite=part.ray_cast(begin,begin+inward*55.)
                if opposite:data.append([s*y,z,np.linalg.norm(np.array(opposite[0].position)-pt)])
    return data
if __name__=='__main__':
    import sys
    d={str(k):test(Path(k)) for k in sys.argv[2:]}
    Path(sys.argv[1]).write_text(json.dumps(d,indent=1))
    for k,t in d.items():
        a=np.array(t);print(k,len(a),a[a[:,2].argmin()],np.percentile(a[:,2],[5,50,95]),flush=True)
