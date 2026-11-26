"""Rebuild the local muzzle mask on the verified 380d head.

Pass the world-mesh folder created by reopening the 380d FreeCAD model.
OLA_PORTRAIT_WORK selects the output folder used by the portrait pipeline.
"""

from argparse import ArgumentParser
from functools import partial
from hashlib import sha256
from pathlib import Path
from shutil import copy2
import json

import trimesh

import assemble
import sculpt
from assemble_head import box, cleaned_shell
from head_surface import to_mesh, to_mf


BASELINE_SHA = "380d3a3d85ff6df0f175d7a260d3a1d09612c0798c1d54de1176143a519c92aa"
PINNED_INPUTS = {
    "Ola_Cranium.stl": "391b8d2f0075d85fb4f3f9bcbb2a59281997ba869bc523386e38b817e9b4b747",
    "Ola_Nose.stl": "f085a5a2b9e84080f04e57f76d269f964a2bee5a7ef616091e92a5632e84c82e",
    "Nose-sculpt.stl": "0ad1964d71fd8e13606aa75f1a509ce1894fb90f98f42c75fe9d1b505f65cd0f",
    "Ola_Insert_Cam.stl": "fad7da23acb41eb60ad8a35a5fa1041d7971c874fda46b4a0e979d289afabea8",
    "Ola_Insert_ToF.stl": "a3f04f8811f6e4018fba58420215d8b2b9429d2012281a5dddce34dfd43089f7",
}


def lower_volume(x, y, z):
    """Join two convex pads to a receding chin inside the facial window."""
    smooth = sculpt.smooth
    weight = smooth((-x - 204.) / 17.) * smooth((z - 82.) / 4.)
    weight = weight * (1. - smooth((z - 108.8) / 10.2)) * (1. - smooth((abs(y) - 46.5) / 13.5))
    original = sculpt.head_volume(x, y, z)
    rounded = sculpt.head_volume(x, y, z, rounded_muzzle=True)
    return original + weight * (rounded - original)


def assembled_mask(face_volume, hardware, cable_space, target, *, soft_inner_brow=False):
    sculpt.make_mask_fields(face_volume, soft_inner_brow=soft_inner_brow)
    new_mask = assemble.build_mask(
        assemble.load("Cranium-sculpt"), assemble.load("Cranium-outer"), hardware, cable_space
    )
    new_mask, _ = assemble.eyes(new_mask, hardware)
    new_mask, _ = assemble.nose(new_mask)
    new_mask = cleaned_shell(new_mask, "local muzzle surface").set_tolerance(.006).simplify(.018)
    to_mesh(new_mask).export(target)
    return to_mf(trimesh.load_mesh(target))


def close_mesh(solid, target):
    to_mesh(solid).export(target)
    mesh = trimesh.load_mesh(target)
    volume = mesh.volume
    # STL quantization can duplicate coplanar triangles along the join.
    mesh.update_faces(mesh.nondegenerate_faces() & mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    assert mesh.is_volume and mesh.body_count == 1
    assert abs(mesh.volume - volume) < .005
    mesh.export(target)
    return mesh


def build(source):
    data = json.loads((source / "native-final-scene-receipt.json").read_text(encoding="utf-8"))
    assert data["native_sha256"] == BASELINE_SHA
    for name, digest in PINNED_INPUTS.items():
        assert sha256((source / name).read_bytes()).hexdigest() == digest, name

    work = sculpt.WORK
    work.mkdir(exist_ok=True)
    for mesh in source.glob("Ola_*.stl"):
        if mesh.name != "Ola_Cranium.stl":
            copy2(mesh, work / mesh.name)
    copy2(source / "Nose-sculpt.stl", work / "Nose-sculpt.stl")

    hardware = assemble.clearance_models()
    cable_space = assemble.cable_space()
    original = to_mf(trimesh.load_mesh(source / "Ola_Cranium.stl"))
    muzzle_region = box((-255., -61., 79.), (52., 122., 41.))
    brow_region = box((-255., -35.2, 147.5), (38.5, 70.4, 39.))
    target = work / "Ola_Cranium.stl"
    lower = assembled_mask(lower_volume, hardware, cable_space, work / "formed-muzzle.stl")
    mask = to_mf(close_mesh((original - muzzle_region) + (lower ^ muzzle_region), target))
    upper_volume = partial(sculpt.head_volume, soft_inner_brow=True)
    brow = assembled_mask(upper_volume, hardware, cable_space, work / "formed-inner-orbits.stl",
                          soft_inner_brow=True)
    assembled = close_mesh((mask - brow_region) + (brow ^ brow_region), target)

    patched = to_mf(assembled)
    region = muzzle_region + brow_region
    outside = {
        "addition_mm3": float(((patched - original) - region).volume()),
        "removal_mm3": float(((original - patched) - region).volume()),
    }
    assert max(map(abs, outside.values())) < .005, outside
    report = {
        "baseline_native_sha256": BASELINE_SHA,
        "world_sha256": {"Ola_Cranium": sha256(target.read_bytes()).hexdigest()},
        "muzzle_and_chin_bounds_mm": list(muzzle_region.bounding_box()),
        "inner_orbits_bounds_mm": list(brow_region.bounding_box()),
        "exterior_of_edit_region": outside,
    }
    (work / "muzzle-geometry.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(report, flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="verified 380d world mesh directory")
    build(parser.parse_args().baseline)
