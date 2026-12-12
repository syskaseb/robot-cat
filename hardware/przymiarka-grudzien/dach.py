"""Rebuild the fixed collar only. Run python -B dach.py beside the December assembly.
Requires NumPy, SciPy, trimesh, manifold3d. No FreeCAD GUI or Git checkout of earlier models.
"""
import hashlib
import io
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile

import manifold3d as md
import numpy as np
from scipy.interpolate import CubicSpline
import trimesh as tm

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'Mruczek-grudzien.FCStd'
RESULT = ROOT / 'Mruczek-kolnierz.FCStd'
PRINT = ROOT / 'Kolnierz_staly.stl'
OFFSET = [75, 3, -71.25]
POINTS = [(-40,-44), (-34,-43), (-29,-40), (-8.5,-46.5), (-8.5,-30.5), (13,-41.5)]


def solid(m):
    s = md.Manifold(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))
    assert s.status() == md.Error.NoError
    return s


def box(lo, hi):
    return md.Manifold.cube(np.subtract(hi, lo)).translate(lo)


def mesh(s):
    data = s.to_mesh64()
    return tm.Trimesh(data.vert_properties[:, :3], data.tri_verts, process=False)


def ease(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def heights(x, y):
    # Reconstruct the unbroken crown from transverse and longitudinal sections
    # outside the apertures. The perimeter tapers inside the original skin.
    length = CubicSpline(np.arange(-57, 20, 4),
        [182.98,182.71,182.43,182.16,181.82,181.46,181.11,180.78,
         180.48,180.17,179.89,179.79,179.69,179.59,179.49,179.37,
         179.13,178.78,178.38,177.98])
    cross = CubicSpline([-62,-60,-53,-50,-46,-41,-36,-33,-28,-25,-22,-19],
                        [-.96,-.78,-.21,0,.26,.48,.70,.82,.98,1.04,1.10,1.15])
    base = length(x) + cross(y)
    # A single crown over both pairs of ears, rolling down towards the lead.
    crest = CubicSpline([-55,-45,-36,-29,-20,-9,-5,2,9,14,19],
                        [184.1,184.6,184.6,184.2,183.3,182.95,182.8,182.0,181,180.85,180.6])
    start = ease(x, -55, -44)
    end = ease(x, 18.65, 14.45)
    front = ease(y, -60, -48)
    # Return to the original touch panel before the electrode centre.
    rear = ease(y, -20.5 - 4.5*ease(x,-21,-8), -29.5 - 7*ease(x,-3,10))
    weight = start*end*front*rear
    outer = base - .16 + weight*(crest(x) - .002*(y+39)**2 - base + .16)
    return base - .86, outer


def skin():
    x,y = np.meshgrid(np.linspace(-55,18.65,212), np.linspace(-60,-20.5,115))
    low, high = heights(x,y)
    j = np.arange(x.size).reshape(x.shape)
    a,b,c,d = [p.ravel() for p in (j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1])]
    face = np.vstack([np.c_[a,b,c], np.c_[a,c,d]])
    rim = np.r_[j[0,:-1],j[:-1,-1],j[-1,:0:-1],j[:0:-1,0]]
    nxt = np.roll(rim,-1)
    n = x.size
    faces = np.vstack([face, face[:,::-1]+n, np.c_[rim,rim+n,nxt+n], np.c_[rim,nxt+n,nxt]])
    vertices = np.vstack([np.c_[x.ravel(),y.ravel(),z.ravel()] for z in (high,low)])
    return solid(tm.Trimesh(vertices,faces,process=False))


def pockets():
    # Keep a continuous channel above the YAW connector, and round the
    # transitions into the pockets. Tools stop above the lower mounting details.
    def capsule(a,b,r,z):
        ball = md.Manifold.sphere(r, 48)
        floor = 175.55 if z < 179 else 176.8
        def end(xy):
            return ball.translate((*xy,z-r)) + md.Manifold.cylinder(z-r-floor,r,r,48).translate((*xy,floor))
        return end(a).hull() if a == b else (end(a)+end(b)).hull()

    channel = capsule((-45,-44.7),(-29,-40),3.7,182.65)
    left = capsule((-31.4,-46.25),(-31.4,-30.2),3.5,182.25)
    right = capsule((-8.5,-46.25),(-8.5,-30.2),3.35,181.38)
    lead = capsule((11.05,-41.11),(14.8,-41.11),1.85,178.95)
    return channel + left + right + lead


def build(old):
    crown = skin()
    relief = pockets()
    result = (solid(old) + crown) - relief
    assert result.status() == md.Error.NoError
    return mesh(result)

def read_bms(raw):
    n,f = struct.unpack_from('<II',raw,264)
    assert len(raw) == 272 + 12*n + 24*f + 24
    v = np.frombuffer(raw,'<f4',3*n,272).reshape(-1,3)
    a = np.frombuffer(raw,'<u4',6*f,272+12*n).reshape(-1,6)
    return tm.Trimesh(v,a[:,:3],process=False)


def encode(raw, m):
    # FreeCAD stores one adjacent triangle for each directed edge.
    v = np.asarray(m.vertices,dtype='<f4')
    f = np.asarray(m.faces,dtype='<u4')
    u = f.ravel().astype(np.int64)
    w = np.roll(f,-1,axis=1).ravel().astype(np.int64)
    order = np.argsort(u*len(v)+w)
    rev = np.argsort(w*len(v)+u)
    assert np.array_equal(u[order],w[rev]) and np.array_equal(w[order],u[rev])
    neighbors = np.empty(len(u),dtype='<u4')
    neighbors[order] = rev//3
    a = np.column_stack((f,neighbors.reshape(-1,3)))
    return (raw[:264]+struct.pack('<II',len(v),len(f))+v.tobytes()+a.tobytes()
            +np.stack([v.min(0),v.max(0)]).tobytes())


def check(m):
    assert m.is_volume and m.body_count == 1 and m.area_faces.min() > 0
    s = solid(m)
    assert len(s.decompose()) == 1
    for xy in POINTS:
        hits = s.ray_cast((*xy,175), (*xy,190))
        thickness = (hits[1].distance-hits[0].distance)*15
        print(xy, round(thickness,4))
        assert len(hits)==2 and thickness>1.3
    # The complete TTP223 and YAW pair, and conservative bounds of the lead.
    for name,lo,hi,limit in [
        ('TTP223',[-11,-30,169.9],[14,-10,177.9],.24),
        ('YAW',[-34.27537,-45.11017,166.3],[-4.27537,-31.11017,176.3],.85),
        ('G19',[11.12463,-41.91017,176.12],[14.72463,-40.31017,177.72],.8)]:
        obstacle = box(lo, hi)
        gap = s.min_gap(obstacle,3)
        print(name,round(gap,5))
        assert (s ^ obstacle).is_empty() and gap>limit
    return s


def appearance(src, collar):
    """Match the per-facet colours to the exported meshes, including the recut occiput."""
    doc = src.read("Document.xml")
    gui = src.read("GuiDocument.xml")
    start = doc.index(b'<Object name="Kolnierz_staly">')
    end = doc.index(b'</Properties>', start)
    block = doc[start:end].replace(b'Count="7"', b'Count="8"', 1)
    first = doc.index(b'<Property name="Wykonczenie"')
    last = doc.index(b'</Property>', first) + len(b'</Property>')
    prop = doc[first:last].replace(b'I10_Maska_kolor', b'Kolnierz_kolor')
    doc = doc[:start] + block + b'    ' + prop + b'\n            ' + doc[end:]
    start = gui.index(b'name="Kolnierz_staly"')
    first = gui.index(b'<Property name="Coloring"', start)
    last = gui.index(b'</Property>', first)
    gui = gui[:first] + gui[first:last].replace(b'false', b'true') + gui[last:]

    def colors(raw, rgb):
        count = struct.unpack_from('<I', raw, 268)[0]
        return struct.pack('<I', count) + bytes([255, *rgb[::-1]]) * count

    return {'Document.xml': doc, 'GuiDocument.xml': gui,
            'I10_Potylica_kolor': colors(src.read('MeshKernel7.bms'), (51, 52, 53)),
            'Kolnierz_kolor': colors(collar, (55, 58, 62))}


def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == '6b2d7cebf9347ca49a7f896970205ee662128aa0d99ea13481616235a5d516a5'
    with zipfile.ZipFile(SOURCE) as src:
        obj = ET.fromstring(src.read('Document.xml')).find("./ObjectData/Object[@name='Kolnierz_staly']")
        key = obj.find("./Properties/Property[@name='Mesh']/Mesh").get('file')
        raw = src.read(key)
        old = read_bms(raw)
        new = build(old)
        # Round once for FreeCAD and weld duplicates at float32 precision.
        m = tm.Trimesh(new.vertices.astype('<f4'),new.faces)
        m.update_faces(m.area_faces>0)
        m.remove_unreferenced_vertices()
        updated = encode(raw,m)
        native = read_bms(updated)
        s = check(native)
        data = m.copy().apply_translation(OFFSET).export(file_type='stl')
        stl = tm.load(io.BytesIO(data),file_type='stl').apply_translation(-np.array(OFFSET))
        printed = check(stl)
        assert abs(printed.volume()-s.volume()) < .1 and len(stl.faces)==len(native.faces)
        allowance = stl.extents+[16,16,8]
        assert max(allowance) < 256 and abs(stl.bounds[0,2]+OFFSET[2])<1e-6
        print('facets, volume, allowance',len(m.faces),m.volume,allowance)
        print('sha256',hashlib.sha256(data).hexdigest())
        changes = {key: updated, **appearance(src, updated)}
        with zipfile.ZipFile(RESULT,'x',zipfile.ZIP_DEFLATED,compresslevel=2) as out:
            for name in src.namelist():
                out.writestr(name,changes[name] if name in changes else src.read(name))
                if name == key:
                    out.writestr('Kolnierz_kolor', changes['Kolnierz_kolor'])
        with zipfile.ZipFile(RESULT) as saved:
            assert saved.testzip() is None
            assert set(saved.namelist()) == set(src.namelist()) | {'Kolnierz_kolor'}
            assert all(saved.read(k) == v for k,v in changes.items())
            assert all(saved.getinfo(k).CRC == src.getinfo(k).CRC
                       for k in src.namelist() if k not in changes)
        PRINT.write_bytes(data)
        assert PRINT.read_bytes()==data


if __name__ == '__main__':
    main()
