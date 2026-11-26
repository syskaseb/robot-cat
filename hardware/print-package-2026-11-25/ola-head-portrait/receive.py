"""Bind the final model, local checks, images and print inventory."""
import json

import numpy as np
import trimesh

from sculpt import HERE, WORK
from assemble import COLORS
from _common import W as BASE_WORK, filesystem_sha

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def check_saved_portrait(native):
    """Verify the published portrait and its pinned checks without rebuilding."""
    sha = native["sha256"]
    checks = read(HERE/"head-delta-checks.json")
    index = read(HERE/"head-print-index.json")
    assert checks["native_sha256"] == index["native_sha256"] == native["scene"]["native_sha256"] == sha
    assert not checks["physical_pass"] and not index["physical_pass"]
    for name, sha_key in (
        ("head-delta-checks.json", "localized_verification_sha256"),
        ("pomiary-proporcji.json", "proportions_sha256"),
        ("head-print-index.json", "indexed_prints_sha256"),
    ):
        assert filesystem_sha(HERE/name) == native[sha_key], name
    pinned = native["image_sha256"] | native["source_files_sha256"]
    assert all(filesystem_sha(HERE/name) == digest for name, digest in pinned.items())
    changed = {
        part["native_name"] for part in index["parts"] if part["status"] == "revised"
    }
    assert changed == native["changed_prints"].keys()
    assert len(changed) == index["replacement_count"]
    for part in index["parts"]:
        assert filesystem_sha(HERE/part["filename"]) == part["sha256"]
        assert part["watertight"] and max(part["envelope_with_allowance_mm"]) < 256.
    world = {key: row["world_sha256"] for key, row in native["changed_prints"].items()}
    assert checks["static"]["world_sha256"] == checks["motion"]["world_sha256"] == world
    print(sha, native["objects"], len(native["image_sha256"]), len(index["parts"]), flush=True)


def bind():
    receipt_path=HERE/"native-head-readback.json"
    native=read(receipt_path)
    sha=native["sha256"]
    assert filesystem_sha(HERE/native["native_file"])==sha
    if "source_files_sha256" in native:
        check_saved_portrait(native)
        return
    scene=read(WORK/"native-final-scene-receipt.json")
    assert scene["native_sha256"]==sha
    prints=read(HERE/"head-print-index.json")
    assert sha==prints["native_sha256"]
    assert prints["replacement_count"]==len(COLORS)
    assert all((row["native_name"] in COLORS)==(row["status"]=="revised") for row in prints["parts"])
    assert all(filesystem_sha(HERE/row["filename"])==row["sha256"] for row in prints["parts"])
    meshes={}
    for n,data in native["changed_prints"].items():
        meshes[n]=filesystem_sha(WORK/(n+".stl"))
        assert meshes[n]==data["world_sha256"]
    still=read(WORK/"static.json")
    motion=read(WORK/"motion.json")
    assert still["world_sha256"]==motion["world_sha256"]==meshes
    for subsection in ("optics","actual_contacts","front_insertion","carrier_and_device_insertion","ear_inlay_insertion"):
        for rows in still[subsection].values():
            samples=rows.values() if isinstance(rows,dict) else rows
            for value in samples:
                assert abs(value["mm3"])<.001,(subsection,value)
    assert all(abs(v["mm3"])<.001 for v in still["print_pairs"].values())
    assert all(r["surface_pairs"]==0 for r in motion["cable_witnesses"].values())
    assert all(r["all_pose_lower_bound_mm"]>0. and not r["contact"] and not r["uncertified"]
               for r in motion["swept_clearance"].values())
    # Inherited head back is on the same pitch group; compare both cases
    # with the same complete-solid PETG assumption.
    masses={}
    for label,folder in (("d12b930e",BASE_WORK),("c07941ad",WORK.with_name("ola-portrait-c079-world")),("7f4853ef",WORK.with_name("ola-portrait-7f-world")),("93c5875b",WORK.with_name("ola-portrait-93-world")),("portrait",WORK)):
        names=list(COLORS)+["Ola_Pitchback"]
        placed=[trimesh.load_mesh((BASE_WORK if n=="Ola_Pitchback" else folder)/(n+".stl")) for n in names]
        mass=np.array([m.volume*.00127 for m in placed])
        cg=np.average([m.center_mass for m in placed],axis=0,weights=mass)
        a=np.deg2rad(-10.)
        torque=mass.sum()*abs((cg[0]+159.)*np.cos(a)+(cg[2]-121.)*np.sin(a))/10000.
        masses[label]={"solid_PETG_g":round(float(mass.sum()),2),
                       "printed_gravity_moment_at_minus_10_kgf_cm":round(float(torque),4)}
    motion["factory_lead_source_semantics"]={
        "F19_label":"neutral occupied lay reference",
        "evaluated":"Near-saddle occupied region follows yaw with the servo; continuous relative pitch clearance.",
        "dry_fit":"Flexible free length between the moving saddle and fixed electronics needs an unpowered bend/slack check.",
    }
    checks={"native_sha256":sha,"source_sha256":native["source_sha256"],"static":still,
            "motion":motion,"pitch_group_mass":masses,"frontal_projection":read(WORK/"front-geometry.json"),
            "physical_pass":False}
    out=HERE/"head-delta-checks.json"
    out.write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8",newline="\n")
    images=[*sorted((HERE/"views").glob("*.png")),*sorted((HERE/"comparison").glob("*.png"))]
    assert len(list((HERE/"views").glob("*.png")))==8
    for n in ("porownanie-twarzy","osiem-ujec","przekroj-optyki","przekroje-ucha","obrysy-uszu","przod","profil","skos"):
        assert (HERE/"comparison"/(n+".png")).is_file(),n
    native.update(scene=scene,
                  image_sha256={p.relative_to(HERE).as_posix():filesystem_sha(p) for p in images},
                  indexed_prints_sha256=filesystem_sha(HERE/"head-print-index.json"),
                  localized_verification_sha256=filesystem_sha(out))
    receipt_path.write_text(json.dumps(native,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(sha,scene["physical_objects_rendered"],len(images),masses,flush=True)

if __name__=="__main__":
    bind()
