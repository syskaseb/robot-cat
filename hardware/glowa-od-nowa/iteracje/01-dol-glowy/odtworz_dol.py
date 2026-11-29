"""Lower cheek and nape drawing, in the neutral assembly's millimetres.

The eye seats, nose and median chin stay on their original axes. Both halves
of the removable skull share the same transverse section through the joint.
Usage from FreeCAD Python: odtworz_dol.py base.FCStd new.FCStd.
"""
from pathlib import Path
import sys
import numpy as np



def blend(value, start, end):
    t = np.clip((value - start) / (end - start), 0., 1.)
    return t**3 * (10. + t * (-15. + 6. * t))


def coordinates(vertices):
    result = vertices.astype(float, copy=True)
    x, y, z = result.T.copy()
    lateral = np.abs(y)
    # A horizontal section retains the median and translates the side wall
    # as a pair (inner/outer). Upper cheek and both screw stations stay fixed.
    # A circular return from the cheek (R45), continued on its tangent
    # below 120 mm. The final lap onto the pitch sleeve is kept stationary.
    drop = np.maximum(155. - z, 0.)
    arc = np.minimum(drop, 35.)
    run = 45. - np.sqrt(45.**2 - arc**2)
    run += (drop - arc) * 35. / np.sqrt(45.**2 - 35.**2)
    # Keep the lower collar's moving overlap. Above the collar the unladen
    # cheek panels can turn further back before meeting the original lip.
    # Bound transverse strain at the lowest cheek sections.
    run = 10. * np.tanh(run / 10.)
    aft = blend(x, -197., -175.)
    # In the rear wing the sleeve bearing lies immediately behind the
    # +Y face at Z140. Keep the planar upper land exactly in place. Its
    # extension below the bearing turns on a circular, tangent guide.
    sag = np.clip(145. - z, 0., 17.)
    radius = 29.
    rim_return = radius - np.sqrt(radius**2 - sag**2)
    rim_return += np.maximum(128. - z, 0.) * 17. / np.sqrt(radius**2 - 17.**2)
    # Blend into the existing lower overlap over the fixed collar. The
    # opposite rear wall shields the drive seen from the ToF side.
    slide = blend(z, 115., 130.) * blend(y, 37., 68.)
    result[:, 1] -= aft * slide * rim_return
    aft = np.maximum(aft, blend(-y, 18., 48.) * blend(x, -199., -166.))

    # Near the lowest median section there is no side wall to draw inward.
    taper = run * blend(lateral, 18., 65.) * (1. - aft)
    # The muzzle ovals converge toward the short chin. This component fades
    # before the transverse seam and shares the tangent at the nose socket.
    muzzle = blend(x, -219., -257.) * blend(z, 158., 143.)
    medial = 2.4 * muzzle * blend(lateral, 12., 32.) * (1. - blend(lateral, 43., 65.))
    result[:, 1] -= np.sign(y) * (taper + medial)
    result[:, 2] += 0.85 * muzzle * blend(lateral, 12., 34.) * (1. - blend(lateral, 43., 65.))
    return result



def payload_names(archive):
    from xml.etree import ElementTree as ET
    entries = ET.fromstring(archive.read('Document.xml')).find('ObjectData')
    return {name: entries.find(f"Object[@name='{name}']/Properties/Property[@name='Mesh']/Mesh").get('file')
            for name in ('Maska', 'Potylica')}


def build(source, dest):
    import copy
    import hashlib
    import tempfile
    import zipfile
    import FreeCAD as App
    import Mesh

    if source.resolve() == dest.resolve() or dest.exists():
        raise ValueError('Podaj nową ścieżkę wyjściową.')
    expected = '75bea10342882ad59646ef52d0dc2501fc14e208c93bf865c378ef933f077f57'
    if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
        raise ValueError('Oczekiwany model bazowy 75bea103.')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
        base_doc = App.openDocument(str(source.resolve()))
        mesh_doc = App.newDocument('DolPoliczkow')
        local = Path(scratch) / 'siatki.FCStd'
        try:
            for name in ('Maska', 'Potylica'):
                points, faces = base_doc.getObject(name).Mesh.Topology
                vertices = np.asarray([tuple(p) for p in points])
                obj = mesh_doc.addObject('Mesh::Feature', name)
                tri = coordinates(vertices)[np.asarray(faces)].astype('float32')
                facets = np.zeros(len(tri), dtype=[('normal','<f4',3),('triangle','<f4',(3,3)),('attribute','<u2')])
                facets['triangle'] = tri
                normal = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
                facets['normal'] = normal / np.maximum(1.e-20, np.linalg.norm(normal, axis=1))[:, None]
                exchange = Path(scratch) / (name + '.stl')
                with exchange.open('wb') as stream:
                    stream.write(bytes(80))
                    stream.write(len(tri).to_bytes(4, 'little'))
                    facets.tofile(stream)
                obj.Mesh = Mesh.Mesh(str(exchange))
                if not obj.Mesh.isSolid() or obj.Mesh.countComponents() != 1:
                    raise ValueError(name)
            mesh_doc.recompute()
            mesh_doc.saveAs(str(local))
        finally:
            App.closeDocument(mesh_doc.Name)
            App.closeDocument(base_doc.Name)
        # Use FreeCAD's own mesh serialization and retain each OEM material
        # and native placement in the self-contained source assembly.
        with zipfile.ZipFile(local) as meshes, zipfile.ZipFile(source) as original:
            before, after = payload_names(original), payload_names(meshes)
            changed = {before[n]: meshes.read(after[n]) for n in before}
            pending = Path(scratch) / 'glowa.FCStd'
            with zipfile.ZipFile(pending, 'w') as result:
                for info in original.infolist():
                    result.writestr(copy.copy(info), changed[info.filename] if info.filename in changed else original.read(info))
            with zipfile.ZipFile(pending) as result:
                if result.testzip() or any(result.read(n) != original.read(n) for n in original.namelist() if n not in changed):
                    raise ValueError('Niezgodność złożenia')
            pending.replace(dest)


if __name__ == '__main__':
    build(*map(Path, sys.argv[1:3]))
