"""Conforming subdivision of real carrier triangles along two elliptical paint boundaries."""
import numpy as np





def split(v,f,value):
    tri=value[f]
    mixed=(tri.min(1)<0)&(tri.max(1)>0)
    # Move numerically coincident crossings to the same side before subdivision.
    new_vertices=[]
    shared={}
    def crossing(a,b):
        k=tuple(sorted((a,b)))
        if k not in shared:
            if abs(value[a])<1.e-7: return a
            if abs(value[b])<1.e-7: return b
            weight=value[a]/(value[a]-value[b])
            shared[k]=len(v)+len(new_vertices)
            new_vertices.append(v[a]+weight*(v[b]-v[a]))
        return shared[k]
    out=list(f[~mixed])
    for face in f[mixed]:
        for sign in (1,-1):
            poly=[]
            for a,b in zip(face,np.roll(face,-1)):
                if sign*value[a]>=0: poly.append(a)
                if value[a]*value[b]<0: poly.append(crossing(a,b))
            for j in range(1,len(poly)-1):
                t=(poly[0],poly[j],poly[j+1])
                if len(set(t))==3: out.append(t)
    return np.vstack((v,new_vertices)),np.asarray(out)


def finish(folder,work,eye):
    import trimesh
    from mesh_core import readmesh
    from head_parts import eye_coordinate
    B,q,_=eye_coordinate(eye)
    part=readmesh(folder/('Oko_'+eye+'.npz')).refine_to_length(1.65).to_mesh()
    v,f=part.vert_properties[:,:3].astype(float),part.tri_verts
    for ry,rz in ((22,18.5),(19.5,16)):
        u,y,z=((v-q)@B).T
        v,f=split(v,f,np.hypot(y/ry,z/rz)-1)
    m=trimesh.Trimesh(v.astype('f'),f,process=True)
    m.update_faces(m.nondegenerate_faces(height=1.e-9))
    if not (m.is_watertight and m.is_winding_consistent and m.body_count==1):
        raise ValueError((eye,m.is_watertight,m.body_count))
    m.export(work/('Oko_'+eye+'.stl'))


def painted(v,f,B,q):
    tri=(v[f]-q)@B
    u,y,z=tri.mean(1).T
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    # Only the forward-facing external surface takes paint.
    return ((np.hypot(y/22,z/18.5)<=1)&(np.hypot(y/19.5,z/16)>=1)&(normal[:,0]<0)&(u<8.5))
