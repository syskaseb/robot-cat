"""Rebuild the measured whole-head prints from the mounted reference fixtures.

Run with the same fixture cache as assemble.py. The output stays in
OLA_PORTRAIT_WORK until a reopened native assembly and checks select it.
"""
from functools import partial
from pathlib import Path
import json

import manifold3d as mf
import numpy as np
from scipy.interpolate import RegularGridInterpolator
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy

import assemble
import portrait_geometry as shape
import sculpt
from assemble_head import box, cleaned_shell
from head_surface import EYES, mesh_sdf, optic_manifold, to_mesh, to_mf
from verify import baseline

WORK = sculpt.WORK
HERE = Path(__file__).resolve().parent

def ear_grid(y, z):
    # X slabs use the same yz lattice, so evaluate its outline once.
    if y.ndim == z.ndim == 3 and y.shape[0] == z.shape[0] == 1:
        key = (y.shape, z.shape, float(y.flat[0]), float(y.flat[-1]),
               float(z.flat[0]), float(z.flat[-1]))
        if key not in ear_grid.cache:
            ear_grid.cache[key] = shape.ear_sections(y, z)
        return ear_grid.cache[key]
    return shape.ear_sections(y, z)

ear_grid.cache = {}

def finishing_yaw_cover():
    profile = json.loads((HERE/'collar-return-stations.json').read_text())
    xs, zs = profile['x_mm'], profile['z_mm']
    offsets = np.zeros((len(xs), len(zs)))
    for dest, (start, row) in zip(offsets, profile['offset_rows']):
        dest[start:start + len(row)] = row
    continuation = RegularGridInterpolator((xs, zs), offsets, bounds_error=False, fill_value=0.)
    model = to_mesh(baseline('Ola_Fore_Collar'))
    points = model.vertices.copy()
    x, y, z = points.T
    scope = (x < -142.) & (y < -94.) & (z > 112.) & (z < 178.01)
    x, y, z = points[scope].T
    reserve = (1. - sculpt.smooth((x + 150.)/8.))*sculpt.smooth((-y - 94.)/4.5)
    points[scope, 1] -= continuation(np.column_stack((x, z)))*reserve
    model.vertices = points
    assert model.is_volume and model.body_count == 1
    model.export(WORK/'Ola_Fore_Collar.stl')

def new_pupil(eye, *, portrait_cup=False):
    iris, cup = assemble.pupil_components(eye, portrait_cup=portrait_cup)
    _, _, cy, cz, *_ = eye
    inner = mf.Manifold.cylinder(24., 16.86, 16.86, 192).rotate((0., 90., 0.)).translate((-237., cy, cz))
    bounds = ((-232., -216.8), (cy - 19., cy + 19.), (cz - 19., cz + 19.))
    plate = to_mf(mesh_sdf(bounds, partial(shape.curved_disk, eye=eye), .25))
    result = cleaned_shell((cup - inner) + plate, eye[0] + ' dark optic face')
    return iris, result

def assemble_optics(skin, outer, hardware, csi):
    mask, parts = assemble.eyes(skin, hardware, portrait_lid=True,
                               portrait_cup=True, pupil_shape=new_pupil)
    lead = assemble.tof_lead()
    backing = mf.Manifold()
    for eye in EYES:
        name = eye[0]
        flange = shape.backing_for(eye) ^ outer
        for key in ('Ola_Insert_', 'Ola_Iris_'):
            flange -= assemble.axial_hull(parts[key + name], -25., .24, .13)
        flange = flange - csi - lead
        for optic in EYES:
            flange -= optic_manifold(optic, .56)
        for n, body in hardware.items():
            if n in ('D21_Carrier', 'D21_Camera_OEM', 'D21_ToF') or 'primary_' in n:
                flange -= assemble.axial_hull(body, -.15, 36., .11)
        assert (flange ^ mask).volume() > 5., name
        backing += flange
    return cleaned_shell(mask + backing, 'backed optic seats'), parts

def ear_pocket(x, y, z):
    border, _, floor, _ = shape.seat_sections(y, z)
    return np.maximum(np.maximum(border + .40, x - floor - .09), -222. - x)

def cut_ear_pockets(skin):
    cuts = []
    for lane in ((21., 97.), (-97., -21.)):
        cuts.append(to_mf(mesh_sdf(((-224., -151.), lane, (154., 248.)), ear_pocket, .31)))
    skin -= mf.Manifold.batch_boolean(cuts, mf.OpType.Add)
    return cleaned_shell(skin, 'ear seats')


def fit_ear_inlays(cable):
    # Fit the thin inlay to the actual exported crown, including the
    # checked manufacturing mesh and its local tolerance.
    crown = assemble.load('Ola_Cranium')
    for side, lane in (('L', (21., 97.)), ('R', (-97., -21.))):
        bounds = ((-218., -149.), lane, (151., 250.))
        form = to_mf(mesh_sdf(bounds, shape.liner, .205))
        part = cleaned_shell(form - crown - cable, 'ear liner ' + side)
        path = WORK/('Ola_Ear_Inlay_' + side + '.stl')
        to_mesh(part.set_tolerance(.003).simplify(.009)).export(path)
        result = settled(trimesh.load_mesh(path))
        result.export(path)
        assert trimesh.load_mesh(path).is_volume
        print(path.stem, len(result.faces), flush=True)


def fine_mesh(ranges, field, step, *, refine=None):
    axes=[np.arange(lo,hi+step*.1,step,dtype=np.float32) for lo,hi in ranges]
    dims=tuple(map(len,axes))
    values=np.empty(dims,dtype=np.float32,order='F')
    for k in range(0,dims[0],14):
        x=axes[0][k:k+14,None,None]
        y,z=axes[1][None,:,None],axes[2][None,None,:]
        values[k:k+14]=field(x,y,z)
    image=vtk.vtkImageData()
    image.SetDimensions(*dims)
    image.SetOrigin(*(float(a[0]) for a in axes))
    image.SetSpacing(step,step,step)
    image.GetPointData().SetScalars(numpy_to_vtk(values.ravel(order='F'),deep=True))
    poly=vtk.vtkFlyingEdges3D()
    poly.SetInputData(image)
    poly.SetValue(0,0.)
    poly.ComputeNormalsOff()
    poly.Update()
    stl=poly.GetOutput()
    p=vtk_to_numpy(stl.GetPoints().GetData())
    f=vtk_to_numpy(stl.GetPolys().GetConnectivityArray()).reshape(-1,3)
    result=trimesh.Trimesh(vertices=p,faces=f,process=False)
    if result.volume<0.: result.invert()
    if result.body_count>1:
        parts=sorted(result.split(only_watertight=False),key=lambda a:-abs(a.volume))
        assert all(abs(a.volume)<.1 for a in parts[1:]),[a.volume for a in parts[:10]]
        result=parts[0]
    print('finemesh raw facets and volume',len(result.faces),result.is_watertight,result.is_volume,result.body_count,flush=True)
    assert result.is_volume
    if refine is not None:
        xyz=result.vertices.copy()
        selected=refine(*xyz.T)
        region=xyz[selected]
        delta=np.eye(3)*.13
        for i in range(2):
            value=field(*region.T)
            normal=np.column_stack([(field(*(region+d).T)-field(*(region-d).T))/.26 for d in delta])
            vector=normal*(value/np.maximum(np.sum(normal*normal,axis=1),.10))[:,None]
            region-=np.clip(vector,-.22,.22)
        xyz[selected]=region
        result.vertices=xyz
    assert result.is_volume
    return result

def settled(mesh):
    if mesh.is_volume and mesh.body_count==1:
        return mesh
    start=mesh.volume
    mesh.update_faces(mesh.nondegenerate_faces()&mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    if mesh.is_volume:
        return mesh
    # STL welding can place a doubled, zero-volume boolean seam on the
    # closed solid. Accept only the independently watertight component,
    # with no volume carried by any of the removed faces.
    pieces=mesh.split(only_watertight=False,repair=False)
    volumes=np.array([abs(piece.volume) for piece in pieces])
    largest=int(np.argmax(volumes))
    body=pieces[largest]
    if (body.is_volume and body.body_count==1 and
        np.delete(volumes,largest).sum()<.000001 and
        abs(body.volume-start)<.000005):
        return body
    counts=np.bincount(mesh.edges_unique_inverse)
    fault=mesh.edges_unique[counts!=2]
    size=np.linalg.norm(mesh.vertices[fault[:,0]]-mesh.vertices[fault[:,1]],axis=1)
    short=fault[size<.00008]
    assert len(short)<=12 and len(fault)<=36 and len(short)>0,(len(fault),len(short))
    xyz=mesh.vertices.copy()
    xyz[short[:,1]]=xyz[short[:,0]]
    mesh.vertices=xyz
    mesh.merge_vertices()
    mesh.update_faces(mesh.nondegenerate_faces()&mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    assert mesh.is_volume and mesh.body_count==1 and abs(mesh.volume-start)<.005
    return mesh

def export(name,solid):
    p=WORK/(name+'.stl')
    error=None
    for tolerance,simplification in ((.005,.020),(.004,.014),(.002,.009),(.0,.0)):
        baked=solid.set_tolerance(tolerance).simplify(simplification) if tolerance else solid
        before=to_mesh(baked)
        before.export(p)
        try:
            mesh=settled(trimesh.load_mesh(p))
        except AssertionError as exc:
            error=exc
            continue
        mesh.export(p)
        exact=trimesh.load_mesh(p)
        if exact.is_volume and exact.body_count==1:
            break
    else:
        raise AssertionError((name,'could not export the exact single solid')) from error
    print(name,len(mesh.faces),mesh.bounds.round(4).tolist(),flush=True)

def run():
    WORK.mkdir(exist_ok=True)
    finishing_yaw_cover()
    wall = partial(sculpt.shell, face_volume=shape.face_field, soft_inner_brow=True,
                   ear_sections=ear_grid, ear_well_profile=shape.recess)
    detail = lambda x, y, z: (x < -197.) & (abs(y) < 68.) & (z < 101.)
    fine_mesh(shape.RANGES, wall, .48, refine=detail).export(WORK/'Cranium-sculpt.stl')
    skin = partial(sculpt.outline, face_volume=shape.face_field, ear_sections=ear_grid)
    fine_mesh(((-263., -113.), *shape.RANGES[1:]), skin, .81).export(WORK/'Cranium-outer.stl')
    assemble_prints()


def assemble_prints():
    hardware, cable = assemble.clearance_models(), assemble.cable_space()
    full_outer = assemble.load('Cranium-outer')
    result = assemble.build_mask(assemble.load('Cranium-sculpt'), full_outer, hardware, cable)
    result, lenses = assemble_optics(result, full_outer, hardware, cable)
    nose, panel, peg = shape.nose_parts()
    travel = assemble.axial_hull(panel, -18., .19, .16) + assemble.axial_hull(peg, -18., .19, .17)
    behind_nose = to_mf(mesh_sdf(((-240., -226.), (-19., 19.), (113., 130.)),
        lambda x, y, z: shape.ellipse(x, y, z, (-233.9, 0., 121.2), (3.7, 15.4, 5.45)), .34))
    for field in EYES:
        behind_nose -= optic_manifold(field, .56)
    result = cut_ear_pockets((result + behind_nose) - travel)
    export('Ola_Nose', nose)
    for n, part in lenses.items():
        export(n, part)
    export('Ola_Cranium', cleaned_shell(result, 'rounded head with closed nose and ear seats'))
    fit_ear_inlays(cable)

if __name__ == '__main__':
    run()
