"""Check the moving head's bench assembly ordering on the measured source parts."""
import json
import numpy as np
import trimesh
from head_surface import HERE,W,PIN,to_mf
from assemble_head import use_fixture

def measure():
    position=json.loads((W/"interfaces"/"mounted-hardware-solid-triangles.json").read_text("utf-8"))
    shell=to_mf(trimesh.load_mesh(W/"Ola_Cranium.stl"))
    old=to_mf(use_fixture("D21_Face"))
    results={}
    carrier=to_mf(trimesh.Trimesh(position["D21_Carrier"][0]["vertices"],position["D21_Carrier"][0]["faces"]))
    rear=to_mf(use_fixture("D19D_PitchBack"))
    for name,body,positions in (
        ("populated_optical_carrier_translation_behind_mask",carrier,(110.,60.,40.,25.,16.,10.,6.,3.,1.,.4,0.)),
        ("rear_skull_translation_after_optical_carrier",rear,(38.,25.,16.,10.,6.,3.,1.,.4,0.)),
    ):
        checks=[]
        for dx in positions:
            part=body.translate((dx,0.,0.))
            a=shell ^ part
            b=old ^ part
            checks.append({"offset_along_X_mm":dx,"new_mask_common_mm3":round(a.volume(),6),
                           "previous_mask_common_mm3":round(b.volume(),6),
                           "new_common_bounds_mm":list(a.bounding_box()) if abs(a.volume())>.001 else None})
        results[name]=checks
    results.update({"source_sha256":PIN,"head_mask_assembly_axis":"X",
                    "modules": "Complete sourced camera and ToF body tested by the longitudinal clearance wells.",
                    "actual_fit":None,"physical_pass":False})
    (HERE/"head-bench-assembly.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf-8")
    print({k:[(r["offset_along_X_mm"],r["new_mask_common_mm3"]) for r in v]
           for k,v in results.items() if isinstance(v,list)},flush=True)

if __name__=="__main__":
    measure()
