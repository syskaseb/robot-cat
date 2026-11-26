"""Finish the lower pad return and the visible nose of the bb9ca88d head.

Pass the verified world-mesh directory for bb9ca88d. OLA_PORTRAIT_WORK
selects the output folder used by the portrait pipeline.
"""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2

import numpy as np
import trimesh

import assemble
from assemble_head import box
from head_surface import blend, ellipse, to_mesh, to_mf
from muzzle import assembled_mask, lower_volume
from sculpt import EYES, WORK, smooth


BASELINE = "bb9ca88d7f8976336393e2b197d319ec3c8a78ae0e00be27fa6a79584be530e9"
INPUTS = {
    "Ola_Cranium": "0a177ad532a9c88b1f2714d6ca4b03cc5d9791677e20e368dc2ea1dbed622c96",
    "Ola_Nose": "f085a5a2b9e84080f04e57f76d269f964a2bee5a7ef616091e92a5632e84c82e",
}


def pad_and_chin_volume(x, y, z):
    """Keep two short pad ovals above a separate, sloped chin return."""
    chin = ellipse(x + .98 * (z - 93.5), y, z, (-208.6, 0., 93.5), (23.25, 47.6, 16.4))
    pads = []
    for side in (-1., 1.):
        lateral = side * y - 20.4
        rise = z - 107.8
        oval_z = rise + .11 * lateral + .0038 * lateral * lateral
        oval_x = x + .045 * rise - .081 * lateral
        pads.append(ellipse(oval_x, lateral, oval_z, (-231.83, 0., 0.), (15.62, 21.27, 15.05)))
    return blend(chin, blend(*pads, .9), 4.5)


def face_volume(x, y, z):
    original = lower_volume(x, y, z)
    u = abs(y)
    anterior = smooth((-x - 204.8) / 23.)
    bottom = smooth((z - 79.) / 9.3)
    top = 1. - smooth((z - 105.9) / 9.7)
    cheeks = 1. - smooth((u - 25.7) / 24.6)
    seat = 1. - (1. - smooth((u - 5.2) / 12.7)) * smooth((z - 96.1) / 10.4)
    weight = anterior * bottom * top * cheeks * seat
    return original + weight * (pad_and_chin_volume(x, y, z) - original)


def lower_return(mask, source):
    sculpt_nose = source / "Nose-sculpt.stl"
    assert sha256(sculpt_nose.read_bytes()).hexdigest() == (
        "0ad1964d71fd8e13606aa75f1a509ce1894fb90f98f42c75fe9d1b505f65cd0f"
    )
    copy2(sculpt_nose, WORK / sculpt_nose.name)
    formed = assembled_mask(face_volume, assemble.clearance_models(), assemble.cable_space(),
                            WORK / "formed-chin.stl")
    prior = to_mf(mask)
    window = box((-255., -61., 79.), (52., 122., 41.))
    joined = (prior - window) + (formed ^ window)
    target = WORK / "Ola_Cranium.stl"
    to_mesh(joined).export(target)
    result = trimesh.load_mesh(target)
    volume = result.volume
    result.update_faces(result.nondegenerate_faces() & result.unique_faces())
    result.remove_unreferenced_vertices()
    if not result.is_volume or result.body_count != 1:
        # Coincident STL triangles at the splice can form zero-volume skins.
        chunks = result.split(repair=False, only_watertight=False)
        solid = [part for part in chunks if part.is_volume]
        assert len(solid) == 1
        assert all(len(part.faces) <= 4 and part.area < .00001 and abs(part.volume) < .0001
                   and np.max(np.abs(part.vertices[:, 2] - 120.)) < .25
                   for part in chunks if part is not solid[0])
        result = solid[0]
    assert abs(result.volume - volume) < .005
    return result


def nose_front(y, z, *, rounded):
    face = -250.4 + .019 * y * y + .071 * (z - 114.8)**2
    camera_x, camera_y, camera_z = EYES[0][1:4]
    side = abs(y)
    if rounded:
        fade = smooth((z - 116.8) / 2.35) * (1. - smooth((side - 2.4) / 4.2))
        side = side + (np.hypot(y, 3.4) - side) * fade
    lateral = (camera_y - side - 5.05) / np.tan(np.deg2rad(51.))
    vertical = (abs(z - camera_z) - 5.05) / np.tan(np.deg2rad(33.5))
    limit = camera_x - np.maximum(lateral, vertical) + .35
    return -blend(-face, -limit, 2.1)


def nose_cap(original):
    """Round the exposed trim transition and hold the seating surfaces."""
    nose = original.subdivide()
    vertices = nose.vertices.copy()
    x, y, z = vertices.T
    anterior_normal = nose.vertex_normals[:, 0]
    region = (z > 116.8) & (abs(y) < 6.6) & (x < -244.) & (anterior_normal < -.05)
    patch = vertices[region]
    x, y, z = patch.T
    recess = nose_front(y, z, rounded=True) - nose_front(y, z, rounded=False)
    starts = patch + np.array((.03, 0., 0.))
    rays = np.tile((1., 0., 0.), (len(starts), 1))
    hits, index, _ = original.ray.intersects_location(starts, rays, multiple_hits=True)
    chord = np.zeros(len(x))
    np.maximum.at(chord, index, hits[:, 0] - x[index])
    remaining = np.maximum(.00001, .84 * chord)
    shift = remaining * np.tanh(recess / remaining)
    shift *= smooth((-anterior_normal[region] - .05) / .38)
    patch[:, 0] += shift
    vertices[region] = patch
    nose.vertices = vertices
    return nose


def build(source):
    receipt = json.loads((source / "native-final-scene-receipt.json").read_text(encoding="utf-8"))
    assert receipt["native_sha256"] == BASELINE
    assert source.resolve() != WORK.resolve(), "Use a new output folder"
    WORK.mkdir(exist_ok=True)
    for name, digest in INPUTS.items():
        stock = source / (name + ".stl")
        assert sha256(stock.read_bytes()).hexdigest() == digest, name
        original = trimesh.load_mesh(stock)
        mesh = lower_return(original, source) if name == "Ola_Cranium" else nose_cap(original)
        assert mesh.is_volume and mesh.body_count == 1, name
        mesh.export(WORK / stock.name)
    for asset in source.glob("Ola_*.stl"):
        if asset.stem not in INPUTS:
            copy2(asset, WORK / asset.name)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="verified bb9ca88d world meshes")
    build(parser.parse_args().baseline)
