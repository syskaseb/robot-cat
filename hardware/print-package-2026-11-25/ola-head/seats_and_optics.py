"""Check final removable panels and real reused bearing regions."""
import json
import numpy as np
import trimesh
import manifold3d as mf
from head_surface import W,HERE,PIN,EYES,to_mf,optic_manifold
from assemble_head import use_fixture,clearance_models,box

def shell(n):
    return to_mf(trimesh.load_mesh(W/(n+".stl")))

def area_and_volume(a,b):
    common=a ^ b
    assert common.status()==mf.Error.NoError
    return {"volume_mm3":round(common.volume(),8),"surface_area_mm2":round(common.surface_area(),8),
            "bounds_mm":list(common.bounding_box()) if not common.is_empty() else None}

def measure():
    c=shell("Ola_Cranium")
    src=to_mf(use_fixture("D21_Face"))
    rear=to_mf(use_fixture("D19D_PitchBack"))
    hardware=clearance_models()
    report={"source_sha256":PIN,"physical_pass":False,"false_positive_near_shared_contact_faces_is_not_waiver":True}
    report["world_parts"]={}
    for n in ("Ola_Cranium","Ola_Nose","Ola_Iris_Cam","Ola_Iris_ToF","Ola_Insert_Cam","Ola_Insert_ToF"):
        d=shell(n)
        optical={f[0]:area_and_volume(d,optic_manifold(f,0.)) for f in EYES}
        report["world_parts"][n]={"nominal_optical_positive_volume":optical}
    rows={}
    for n,q in hardware.items():
        rows[n]={"against_source_mask":area_and_volume(src,q),"against_new_mask":area_and_volume(c,q)}
    rows["D19D_PitchBack"]={"against_source_mask":area_and_volume(src,rear),"against_new_mask":area_and_volume(c,rear)}
    report["module_and_bearing_clearance"]=rows
    report["captured_source_root_shelf_material"]={}
    for s in (-1,1):
        y=28.4 if s>0 else -91.
        shelf=box((-186.,y,150.5),(10.6,62.6,9.))^src
        report["captured_source_root_shelf_material"][str(s)]={"source_mm3":round(shelf.volume(),4),
               "new_overlap_mm3":round((shelf ^ c).volume(),4)}
    n=shell("Ola_Nose")
    report["nose_insertion"]={str(dx):area_and_volume(c,n.translate((dx,0,0)))
                              for dx in (-15.,-7.,-3.,-1.5,-.5,0.)}
    p={}
    for side in ("Cam","ToF"):
        r=shell("Ola_Iris_"+side)
        q=shell("Ola_Insert_"+side)
        row={"rim_mask":area_and_volume(r,c),"rim_insert":area_and_volume(r,q),
             "insert_mask":area_and_volume(q,c)}
        row["insert_insertion"]={str(dx):area_and_volume(c,q.translate((dx,0,0)))
                                   for dx in (-8.,-3.,-1.,0.)}
        p[side]=row
    report["eye_parts"]=p
    (HERE/"head-seats-optical-checks.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("Optics",[(n,{f:q["volume_mm3"] for f,q in d["nominal_optical_positive_volume"].items()})
                   for n,d in report["world_parts"].items()])
    print("Seats", {k:{a:b["volume_mm3"] for a,b in v.items()} for k,v in rows.items()})
    print("Eye interfaces",{s:{k:v["volume_mm3"] for k,v in row.items() if k!="insert_insertion"} for s,row in p.items()})

if __name__=="__main__":
    measure()
