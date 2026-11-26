"""Bind the localized checks and printable set to the reopened native assembly."""
import json
from zipfile import ZipFile
import numpy as np
import trimesh
from _common import F,HERE,PIN,W,filesystem_sha
from fixed_neck import selected_print
from head_surface import to_mesh
from assemble_head import use_fixture

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def write(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def cover_behind_sensors():
    # Linear extremes of every facet lie on the convex hull vertices.
    # The fields extend toward negative X from their rear sensor planes.
    from scipy.spatial.transform import Rotation
    from head_surface import EYES
    threshold=max(f[1]+.17 for f in EYES)
    out={}
    for n in ('Ola_Fore_Collar','Ola_Neck_Sleeve'):
        corners=trimesh.load_mesh(W/(n+'.stl')).convex_hull.vertices
        fixed=n=='Ola_Fore_Collar'
        yz=np.array([-130.,0.,127.]);py=np.array([-159.,0.,121.])
        ry=max(np.linalg.norm((corners-yz)[:,:2],axis=1))
        rp=max(np.linalg.norm(corners-yz,axis=1))+np.linalg.norm(yz-py)
        lowest=1e6
        for y in (range(-20,21,1) if fixed else [0]):
            vy=Rotation.from_euler('z',-y,degrees=True).apply(corners-yz)+yz
            for p in np.arange(-10.,10.01,1.):
                vp=Rotation.from_euler('y',-p,degrees=True).apply(vy-py)+py
                lowest=min(lowest,vp[:,0].min())
        bound=lowest-(ry*np.deg2rad(.5) if fixed else 0.)-rp*np.deg2rad(.5)
        assert bound>threshold
        out[n]={'minimum_whole_mesh_X_in_sensor_frame_mm':round(bound,3),
                'clearance_behind_rearmost_optical_plane_mm':round(bound-threshold,3)}
    return out

def pitched_prints():
    before=W.parent/"ola-2eab1e8a-before"
    names=read(before/"native-final-scene-names.json")
    scene=np.load(before/"native-final-scene.npz")
    vertices,triangles,ids=scene["verts"],scene["faces"],scene["ids"]
    old=[use_fixture("D19D_PitchBack")]
    for idx,name in names.items():
        if name.startswith("Ola_"):
            faces=triangles[ids==int(idx)]
            used,local=np.unique(faces,return_inverse=True)
            old.append(trimesh.Trimesh(vertices[used],local.reshape(-1,3)))
    new=[trimesh.load_mesh(W/(n+".stl")) for n in read(W/"cranial-parts.json")
         if n not in ("Ola_Fore_Collar","Ola_Neck_Sleeve")]
    def load(parts):
        mass=np.array([m.volume*.00127 for m in parts])
        cg=np.average([m.center_mass for m in parts],axis=0,weights=mass)
        return {"solid_PETG_g":round(mass.sum(),2),"centroid_mm":cg.round(3).tolist(),
          "gravity_about_pitch_kgf_cm":{str(p):round(abs((cg[0]+159.)*np.cos(np.deg2rad(p))+
              (cg[2]-121.)*np.sin(np.deg2rad(p)))*mass.sum()/10000.,4) for p in (-10,0,10)}}
    return {"before_2eab1e8a":load(old),"new":load(new),
            "yaw_cover_g_before":round(selected_print("E19_UpperYawCover").volume()*.00127,2),
            "yaw_cover_g_new":round(trimesh.load_mesh(W/"Ola_Neck_Sleeve.stl").volume*.00127,2),
            "assumptions":"Same full solid PETG density 1.27 g/cm3. Moving print geometry only. Electronic, servo and fastening masses unchanged. Fixed fore fairing carried by torso. No dynamic or physical load qualification."}

def run():
    native=read(HERE/"native-head-readback.json")
    sha=native["sha256"]
    assert filesystem_sha(HERE/native["native_file"])==sha and filesystem_sha(F)==PIN
    scene=read(W/"native-final-scene-receipt.json")
    assert scene["native_sha256"]==sha
    with ZipFile(HERE/native["native_file"]) as archive:
        assert archive.testzip() is None
    kit=read(HERE/"head-print-index.json")
    assert len(kit["parts"])==len(native["active_print_names"])==11
    assert {p["native_name"] for p in kit["parts"]}==set(native["active_print_names"])
    for part in kit["parts"]:
        assert part["sha256"]==filesystem_sha(HERE/part["filename"])
        assert part["watertight"] and max(part["envelope_with_allowance_mm"])<256.
    kit["native_sha256"]=sha
    write(HERE/"head-print-index.json",kit)
    local=read(W/"astra-local.json")
    motion=read(W/"astra-motion.json")
    assert all(filesystem_sha(W/(n+".stl"))==ref for n,ref in motion["checked_mesh_sha256"].items())
    assert all(v["mm3"]==0 for x in local["all_optics"].values() for v in x.values())
    assert all(not r["contact"] and not r["uncertified"] and r["all_pose_lower_bound_mm"]>0
               for r in motion["swept_interfaces"].values())
    assert all(r["surface_pairs"]==0 for r in motion["csi"].values())
    assert motion['checked_native_sha256']==sha
    assert all(not r['contact'] and not r['uncertified'] and r['all_pose_lower_bound_mm']>0
               for r in motion['side_leads'].values())
    assert motion['joint_unions_mm3']['fixed_lateral_return']>75.
    for row in motion['side_install'].values():
        if isinstance(row,dict):
            checks=[row['installed']] if 'installed' in row else row.values()
            assert all(abs(r['mm3'])<.001 for r in checks),row
    critical=max(abs(a["mm3"]) for row in local["module_envelopes"].values() for a in row.values())
    assert critical<.001,critical
    pair_max=max(abs(r["mm3"]) for r in local["changed_pairs"].values())
    assert pair_max<.001,pair_max
    ins=max(abs(r["mm3"]) for row in local["bench_assembly"].values() for r in row)
    assert ins<.001,ins
    fixed=motion.pop("assembly")
    assert all(abs(r["mm3"])<.001 for row in fixed.values() for r in row.values()),fixed
    from verify_astra import vertical_entry
    assembly={"fixed_root_entry_0_to_60_mm":vertical_entry(),"native_sha256":sha,"source_sha256":PIN,"front_and_bench":local.pop("bench_assembly"),
              "fore_fairing_vertical_entry_dz_mm_and_driver_checks":fixed,
              "source_mount":"Four integral spring tabs on fore fairing, original yaw cover tongue, original pitchback M2 interfaces.",
              "physical_pass":False}
    write(HERE/"head-bench-assembly.json",assembly)
    local.update(native_sha256=sha,source_sha256=PIN,motion=motion,printed_drive_load=pitched_prints(),
                 swept_optical_cover_clearance=cover_behind_sensors())
    write(HERE/"head-delta-checks.json",local)
    for n in ("head-seats-optical-checks.json","optics-mount-stack.json"):
        data=read(HERE/n)
        data["native_sha256"]=sha
        write(HERE/n,data)
    stack=read(HERE/"optics-mount-stack.json")["assemblies"]
    assert len(stack)>=32 and all(not r["surface_pairs"] or abs(r["common_mm3"])<.001
                                 for row in stack.values() for r in row.values())
    assert read(HERE/"head-seam-rays.json")["native_sha256"]==sha
    native["scene"]=scene
    native["geometry_and_checks"]={n:filesystem_sha(HERE/n) for n in ("head-bench-assembly.json",
       "head-seats-optical-checks.json","optics-mount-stack.json","head-delta-checks.json","head-seam-rays.json","head-print-index.json")}
    images=[*sorted((HERE/"views").glob("*.png")),*sorted((HERE/"comparison").glob("*.png"))]
    assert len(list((HERE/"views").glob("*.png")))==8
    native["image_sha256"]={p.relative_to(HERE).as_posix():filesystem_sha(p) for p in images}
    write(HERE/"native-head-readback.json",native)
    print(sha,scene["physical_objects_rendered"],"prints",len(kit["parts"]),local["printed_drive_load"],flush=True)

if __name__=="__main__":
    run()
