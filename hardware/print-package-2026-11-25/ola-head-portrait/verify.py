"""Check the localized change from d12b930e in its mounted frame."""
import json
from itertools import combinations

import manifold3d as mf
import numpy as np
import trimesh

from sculpt import BASE, HERE, WORK
from assemble import COLORS, load, tof_lead
from assemble_head import box, clearance_models
from head_surface import W as BASE_WORK, EYES, optic_manifold, to_mesh, to_mf
from head_checks import POSES, contact, load_mesh
from neck_shroud import pitch, source, yaw
from _common import filesystem_sha
from verify_astra import clearance_over_motion, describe

def baseline(name):
    return to_mf(load_mesh(BASE_WORK,name))

def optical_and_hardware(new):
    reserves=clearance_models()
    raw=json.loads((BASE_WORK/"interfaces/mounted-hardware-solid-triangles.json").read_text())
    devices={name:mf.Manifold.hull_points(np.concatenate([row["vertices"] for row in raw[name]]))
             for name in ("D21_Camera_OEM","D21_ToF")}
    carrier=raw["D21_Carrier"][0]
    devices["D21_Carrier"]=to_mf(trimesh.Trimesh(carrier["vertices"],carrier["faces"]))
    devices.update({n:s for n,s in reserves.items() if n not in devices})
    actual_new=new
    optics={name:{f[0]:describe(part,optic_manifold(f,.12)) for f in EYES}
            for name,part in actual_new.items()}
    neighboring={"Ola_Pitchback":baseline("Ola_Pitchback"),"ToF_lead_envelope":tof_lead(),**devices}
    contacts={name:{k:describe(part,s) for k,s in neighboring.items()} for name,part in new.items()}
    pairs={a+"/"+b:describe(actual_new[a],actual_new[b]) for a,b in combinations(actual_new,2)}
    crown=new["Ola_Cranium"]
    inserts={n: [describe(part.translate((dx,0.,0.)),crown) for dx in (-15.,-5.,-2.,-.5,0.)]
             for n,part in actual_new.items() if n!= "Ola_Cranium" and "Ear_Inlay" not in n}
    for field in ("Cam","ToF"):
        iris=actual_new["Ola_Iris_"+field]
        stable=crown+new["Ola_Insert_"+field]
        inserts["Iris_in_oprawa_"+field]=[describe(iris.translate((dx,0,0)),stable)
                                          for dx in (-15.,-5.,-1.,-.25,0.)]
    mount={"x_plus_0p10_mm_washer_witness":{}}
    for n in ("D22_Back_L_NutWasher","D22_Back_R_NutWasher"):
        washer=devices[n].translate((.10,0,0))
        mount["x_plus_0p10_mm_washer_witness"][n]={
            "source":describe(baseline("Ola_Cranium"),washer)["mm3"],
            "portrait":describe(crown,washer)["mm3"]}
    slide={}
    for name in ("D21_Camera_OEM","D21_ToF","D21_Carrier",*(
           n for n in devices if n.startswith(("D21_CAM_primary_", "D21_TOF_primary_")))):
        slide[name]=[describe(devices[name].translate((dx,0,0)),
                             crown+new["Ola_Insert_Cam"]+new["Ola_Insert_ToF"])
                     for dx in (0.,1.,3.,6.,10.,20.,35.)]
    rear=baseline("Ola_Pitchback")
    slide["rear_cover"]=[describe(rear.translate((dx,0,0)),crown)
                         for dx in (0.,.4,1.,3.,6.,10.,20.,40.)]
    ear_install={}
    for n in ("Ola_Ear_Inlay_L","Ola_Ear_Inlay_R"):
        ear_install[n]=[describe(new[n].translate((dx,0,0)),crown) for dx in (-25.,-15.,-10.,-8.,-5.,-4.,-3.,-2.,-1.,-.5,0.)]
    return dict(optics=optics,actual_contacts=contacts,print_pairs=pairs,
                front_insertion=inserts,carrier_and_device_insertion=slide,
                ear_inlay_insertion=ear_install,bolt_bearing=mount)

def motion(new):
    previous=WORK.with_name("ola-portrait-93-world")
    old_parts=mf.Manifold.batch_boolean(
        [to_mf(load_mesh(previous,n)) for n in new],mf.OpType.Add)
    total=mf.Manifold.batch_boolean(list(new.values()),mf.OpType.Add)
    # Only volume newly occupied by the revised shell and fittings.
    added=(total-old_parts).simplify(.028)
    assert added.volume()>.05
    results={}
    both=(-20.,20.),(-10.,10.)
    p_only=(0.,0.),(-10.,10.)
    for name,target,ys,ps in (
        ("fixed_collar",baseline("Ola_Fore_Collar"),*both),
        ("fixed_lower_shroud",source("D24_FrontLowerShroud"),*both),
        ("front_frame",source("H19_FrontFrame_Print"),*both),
        ("yaw_cover",baseline("Ola_Neck_Sleeve"),*p_only),
        ("yaw_saddle",source("D19D_YawSaddle"),*p_only),
        ("pitch_motor",source("MG92B_Head_pitch"),*p_only),
        ("pitch_factory_lead_at_yaw_saddle",source("F19_Field_MG_pitch"),*p_only),
    ):
        results[name]=clearance_over_motion(added,target,ys,ps)
        print(name,results[name],flush=True)
    # Keep the original checked CSI and servo lead guides in their exact
    # positions, and examine the cable where the new face occupies space.
    routes={}
    factory_mesh=load_mesh(BASE_WORK/"interfaces","F19_Field_MG_pitch")
    for y,p in POSES:
        changed=to_mesh(yaw(pitch(added,p),y))
        for key in ("move","park"):
            routes[f"CSI_{key}_{y}_{p}"]=contact(changed,load_mesh(BASE_WORK/"interfaces",f"CSI_{key}_{y}_{p}"))
        from head_checks import moved
        routes[f"pitch_factory_lead_yaw_{y}_{p}"]=contact(changed,moved(factory_mesh,y,0))
    return dict(added_volume_mm3=round(added.volume(),3),swept_clearance=results,
                cable_witnesses=routes,geometry_delta_source="93c5875b")

def run(do_motion):
    geometry={name:load(name) for name in COLORS}
    if do_motion:
        result=motion(geometry)
        filename="motion.json"
    else:
        result=optical_and_hardware(geometry)
        filename="static.json"
    result["source_sha256"]="d12b930e5cc0b1aff213a738f54ddfcd28bf09d6fdf8236f7581f706601b77bf"
    result["world_sha256"]={n:filesystem_sha(WORK/(n+".stl")) for n in COLORS}
    result["physical_pass"]=False
    (WORK/filename).write_text(json.dumps(result,indent=2)+"\n")
    for key,values in result.items():
        if not isinstance(values,dict):continue
        for name,rows in values.items():
            for item in (rows.values() if isinstance(rows,dict) else rows):
                if isinstance(item,dict) and abs(item.get("mm3",0.))>.001:
                    print(key,name,item,flush=True)
            if isinstance(rows,dict) and rows.get("surface_pairs"):
                print(key,name,rows,flush=True)

if __name__=="__main__":
    import sys
    run("--motion" in sys.argv)
