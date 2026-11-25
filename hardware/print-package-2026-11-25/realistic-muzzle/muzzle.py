"""Deform only the front of the verified mask and nose, preserving their mating map."""
from dataclasses import dataclass
from hashlib import sha256
import json
import manifold3d as mf
from pathlib import Path
from tempfile import gettempdir
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import numpy as np
from scipy.spatial.transform import Rotation
import trimesh

OUT = Path(__file__).resolve().parent
PACKAGE = OUT.parent
SOURCE = PACKAGE / "s0-keyless/mounted/whole-cat25-s0-mounted.FCStd"
PIN = "4d6055c15a85bcb78fdad51276cf4aec04fba1c269b3a499b05f2e881ae0794e"
WORK = Path(gettempdir()) / "robot-cat-realistic-muzzle"
MASK = "D21_Face"
NOSE = "D21_Nose"
NAMES = {MASK:"25_RealisticFace", NOSE:"25_RealisticNose"}


@dataclass(frozen=True)
class Field:
    name: str
    eye: tuple
    half: tuple
    angles: tuple

    def noseward_limit(self, y, z, relief=0.):
        origin, eye_y, eye_z = self.eye
        hy,hz = np.array(self.half) + relief
        tan_y,tan_z = np.tan(np.deg2rad(self.angles))
        dy=(np.sqrt((y-eye_y)**2+.025)-hy-.15812)/tan_y
        dz=(np.sqrt((z-eye_z)**2+.025)-hz-.15812)/tan_z
        depth = .5*(dy+dz+np.sqrt((dy-dz)**2+.64))-.4
        return origin - np.maximum(0., depth)


CAMERA = Field("Camera Module 3 NoIR Wide",(-219.0,40.,142.),(4.25,4.25),(51.,33.5))
CAMERA_MIRROR = Field("camera counterpart for expression",(-219.0,-40.,142.),(4.25,4.25),(51.,33.5))
TOF = Field("VL53L5CX",(-218.4,-40.,142.),(4.10,2.40),(22.5,22.5))


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


def smooth(t):
    a = np.clip(t,0.,1.)
    return a*a*a*(10. + a*(-15. + 6.*a))


def front_map(p):
    x,y,z = p.T
    # Blend the actual old solid and both cavity surfaces. The same map
    # moves the nose's locating stem and its seat. Rear and optics stations
    # are outside the compact support of the deformation.
    front = smooth((-x-223.2)/22.)
    band = smooth((z-82.)/12.) * smooth((153.-z)/14.) * smooth((58.-np.abs(y))/19.)
    separation = (np.sqrt(y*y+3.) - 18.5) / 21.
    pads = np.exp(-separation**2 - ((z-104.)/14.5)**2)
    ridge = np.exp(-(y/13.3)**2 - ((z-123.)/19.)**2)
    jaw = np.exp(-(y/31.)**2 - ((z-92.)/10.)**2)
    under_tip = smooth((-x-234.)/16.) * np.exp(-(y/16.)**2 - ((z-117.)/16.)**2)
    low = z - front*band*(7.0*under_tip + 1.0*pads)
    want = front*band*(5.9*pads + 7.1*ridge + 2.1*jaw)
    choices=np.stack([f.noseward_limit(y,low,.22) for f in (CAMERA,CAMERA_MIRROR,TOF)])
    peak=choices.max(axis=0)
    limit=peak+.55*np.log(np.exp((choices-peak)/.55).sum(axis=0))
    room=np.maximum(0.,x-limit)
    headroom=.86*np.where(room<1.35,.5*room**2/1.35,room-.675)
    amount=headroom*np.tanh(want/np.maximum(headroom,.000001))
    return np.column_stack((x-amount,y,low))


def source_pair():
    with ZipFile(SOURCE) as new, ZipFile(PACKAGE/"../cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day22-head-first-fit/whole-cat22-head-first-fit.FCStd") as old:
        # Verify that the released print records refer to this exact
        # pair of installed FreeCAD BReps.
        payload={}
        db=[ET.fromstring(z.read("Document.xml")) for z in (new,old)]
        for name in NAMES:
            key=f"ObjectData/Object[@name='{name}']/Properties/Property[@name='Shape']/Part"
            now=new.read(db[0].find(key).get("file"))
            before=old.read(db[1].find(key).get("file"))
            payload[name]={"assembly_BRep_sha256":sha256(now).hexdigest(),
                           "day22_BRep_sha256":sha256(before).hexdigest(),
                           "binary_identity":now==before}
        return payload


def read_world(shape):
    meta, filename = shape
    assert pin(filename)==meta["sha256"]
    original=trimesh.load_mesh(filename,process=False)
    vert, idx=np.unique(np.asarray(original.triangles,dtype=np.float32).reshape(-1,3),axis=0,return_inverse=True)
    faces=idx.reshape(-1,3)
    q,offset=meta["native_to_bed_rotation_xyzw_and_translation_mm"]
    rot=Rotation.from_quat(q)
    world=rot.inv().apply(vert.astype(float)-offset)
    mesh=trimesh.Trimesh(vertices=world,faces=faces,process=False)
    assert mesh.is_volume
    return mesh,rot


def refine_nose(mesh):
    # Conforming refinement along shared long edges, including the skinny
    # triangles on the original optically clipped shoulders. This keeps
    # actual material and both sides of the insert mating surface.
    verts,faces=mesh.vertices.copy(),mesh.faces.copy()
    for _ in range(9):
        edges=np.sort(np.stack((faces,np.roll(faces,-1,axis=1)),axis=2),axis=2)
        u,e_map=np.unique(edges.reshape(-1,2),axis=0,return_inverse=True)
        mids=verts[u].mean(axis=1)
        size=np.linalg.norm(verts[u[:,1]]-verts[u[:,0]],axis=1)
        split=(size>.46)&(mids[:,0]<-236.)&(mids[:,2]>109.)
        if not split.any():
            break
        points=np.full(len(u),-1,dtype=int)
        points[split]=np.arange(len(verts),len(verts)+np.count_nonzero(split))
        out=[]
        for face,mid in zip(faces,points[e_map].reshape(-1,3)):
            a,b,c=face
            count=np.count_nonzero(mid>=0)
            if count==0:
                out.append(face)
            elif count==1:
                k=int(np.argmax(mid>=0))
                a,b,c=np.roll(face,-k)
                e=mid[k]
                out.extend(((a,e,c),(e,b,c)))
            elif count==2:
                k=(int(np.argmax(mid<0))+1)%3
                a,b,c=np.roll(face,-k)
                e,f,_=np.roll(mid,-k)
                out.extend(((a,e,c),(e,b,f),(e,f,c)))
            else:
                e,f,g=mid
                out.extend(((a,e,g),(e,b,f),(f,c,g),(e,f,g)))
        verts=np.vstack((verts,mids[split]))
        faces=np.array(out,dtype=int)
    result=trimesh.Trimesh(vertices=verts,faces=faces,process=False)
    assert result.is_volume and abs(result.volume-mesh.volume)<.001
    return result


def clipped_nose(current):
    # Preserve a small optical guard at the new paired shoulder with the
    # actual nominal field. The mirrored wide field keeps the nose centred.
    actor=mf.Manifold(mf.Mesh(np.asarray(current.vertices,dtype=np.float32),
                              np.asarray(current.faces,dtype=np.uint32)))
    assert actor.status()==mf.Error.NoError
    initial=actor.volume()
    for f in (CAMERA,CAMERA_MIRROR):
        X,Y,Z=f.eye
        ry,rz=np.tan(np.deg2rad(f.angles))
        shape=[]
        for x in (X+.16,-281.):
            depth=max(0.,X-x)
            hy,hz=np.asarray(f.half)+.23+depth*np.array((ry,rz))
            shape.extend((x,Y+dy,Z+dz) for dy in (-hy,hy) for dz in (-hz,hz))
        solid=mf.Manifold.hull_points(np.array(shape,dtype=np.float64))
        actor=actor-solid
    assert actor.status()==mf.Error.NoError and not actor.is_empty()
    reduction=initial-actor.volume()
    assert 0.<=reduction<5.,reduction
    result=actor.to_mesh64()
    nose=trimesh.Trimesh(vertices=np.asarray(result.vert_properties)[:,:3],faces=np.asarray(result.tri_verts),process=False)
    assert nose.is_volume and nose.body_count==1
    return nose,reduction


def make_publishable(candidate, rot, target):
    v=rot.apply(candidate.vertices)
    translation=-v.min(axis=0)
    v=(v+translation).astype(np.float32)
    verts, inv=np.unique(v,axis=0,return_inverse=True)
    ground=trimesh.Trimesh(vertices=verts,faces=inv[candidate.faces],process=False)
    assert len(v)==len(verts) and ground.is_volume
    assert np.min(ground.area_faces)>0
    assembly=ground.split(only_watertight=False)
    shell=[float(r.volume) for r in assembly]
    assert sum(v>0. for v in shell)==1 and all(r.is_watertight for r in assembly)
    ground.export(target,file_type="stl")
    # Audit the raw float32 coordinates in the serialized file.
    read=trimesh.load_mesh(target,process=False)
    coords,idx=np.unique(np.asarray(read.triangles,dtype=np.float32).reshape(-1,3),axis=0,return_inverse=True)
    saved=trimesh.Trimesh(vertices=coords,faces=idx.reshape(-1,3),process=False)
    assert saved.is_volume and len(saved.faces)==len(ground.faces) and saved.bounds[0,2]==0.
    dims=saved.extents
    envelope=dims+np.array([16.,16.,8.])
    assert max(envelope)<256
    return dict(orientation_xyzw=rot.as_quat().tolist(), translation_mm=translation.tolist(),
                dims_mm=dims.round(5).tolist(), with_brim_support_mm=envelope.round(5).tolist(),
                watertight=True,triangles=len(saved.faces),signed_shell_volumes_mm3=shell,sha256=pin(target))


def build():
    assert pin(SOURCE)==PIN
    WORK.mkdir(parents=True,exist_ok=True)
    rows=json.loads((PACKAGE/"head-print-index.json").read_text("utf-8"))["parts"]
    names={k:next(row for row in rows if row["object"]==k) for k in NAMES}
    source_validation=source_pair()
    result={}
    print(source_validation, flush=True)
    for name,stem in NAMES.items():
        original=names[name]
        actual,rotation=read_world((original,PACKAGE/original["filename"]))
        print("baseline",name,actual.bounds.tolist(),actual.volume,flush=True)
        if name==NOSE:
            actual=refine_nose(actual)
        mapped=front_map(actual.vertices)
        change=np.linalg.norm(mapped-actual.vertices,axis=1)>1.e-5
        assert change.any()
        current=trimesh.Trimesh(vertices=mapped,faces=actual.faces,process=False)
        assert current.is_volume and len(current.faces)==len(actual.faces)
        assert np.min(current.area_faces)>0
        old_tri=actual.triangles
        new_tri=current.triangles
        nc=np.cross(new_tri[:,1]-new_tri[:,0],new_tri[:,2]-new_tri[:,0])
        oc=np.cross(old_tri[:,1]-old_tri[:,0],old_tri[:,2]-old_tri[:,0])
        moved=new_tri[np.any(change[actual.faces],axis=1)]
        centres=old_tri.mean(axis=1)
        epsilon=.00015
        jacobian=np.stack([(front_map(centres+v)-front_map(centres-v))/(2*epsilon)
                           for v in epsilon*np.eye(3)],axis=2)
        determinant=np.linalg.det(jacobian)
        expected=np.cross(np.einsum("nij,nj->ni",jacobian,old_tri[:,1]-old_tri[:,0]),
                          np.einsum("nij,nj->ni",jacobian,old_tri[:,2]-old_tri[:,0]))
        sign=np.einsum("ij,ij->i",nc,expected)
        alignment=sign/np.linalg.norm(nc,axis=1)/np.linalg.norm(expected,axis=1)
        print("warp Jacobian and normals",name,determinant.min(),alignment.min(),np.sum(sign<=0),flush=True)
        assert determinant.min()>.025 and np.all(sign>0)
        moved_box = np.stack((moved.reshape(-1,3).min(axis=0),moved.reshape(-1,3).max(axis=0)))
        trimmed=0.
        if name==NOSE:
            current,trimmed=clipped_nose(current)
        s=dict(replaces=original["filename"],figure=source_validation[name],
               old_bounds_mm=actual.bounds.round(5).tolist(),new_bounds_mm=current.bounds.round(5).tolist(),
               old_volume_mm3=actual.volume,new_volume_mm3=current.volume,
               changed_vertex_fraction=float(change.mean()), affected_world_bounds_mm=moved_box.round(5).tolist(),
               greatest_advance_mm=round(float(np.max(actual.vertices[:,0]-mapped[:,0])),5),
               minimum_map_jacobian_det=float(determinant.min()), minimum_triangle_normal_alignment=float(alignment.min()),
               moved_triangles=int(len(moved)),volume_removed_for_optical_guard_mm3=trimmed)
        target=WORK/(stem+".stl")
        s["print"]=make_publishable(current,rotation,target)
        selected=np.any(change[actual.faces],axis=1)
        np.savez(WORK/(name+".npz"),old=actual.vertices,new=current.vertices,faces=actual.faces,moved=selected,
                 new_faces=current.faces,new_moved=np.ones(len(current.faces),dtype=bool) if name==NOSE else selected)
        current.export(WORK/(name+"-world.stl"),file_type="stl")
        result[name]=s
        print("geometry",name,s,flush=True)
    f=WORK/"muzzle-model.json"
    f.write_text(json.dumps({"native_base_sha256":PIN,"parts":result},indent=2)+chr(10),encoding="utf-8",newline=chr(10))


if __name__=="__main__":
    build()
