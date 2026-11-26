"""Join the sculpted cranium to the actual printed bearings and neck rim."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from scipy.spatial.transform import Rotation
import manifold3d as mf
import trimesh
from head_surface import HERE,W, to_mf,to_mesh, EYES,optic_manifold

STATIONS={ "D21_Face":"22_Face", "D19D_PitchBack":"22_PitchBack" }
COLORS={"Ola_Cranium":(58,59,62),"Ola_Neck_Sleeve":(38,39,41),"Ola_Pitchback":(49,50,53),"Ola_Fore_Collar":(55,58,62),"Ola_Ear_Inlay_L":(62,45,40),"Ola_Ear_Inlay_R":(62,45,40),"Ola_Nose":(65,48,40),
        "Ola_Iris_Cam":(193,132,52),"Ola_Iris_ToF":(193,132,52),
        "Ola_Insert_Cam":(21,22,24),"Ola_Insert_ToF":(21,22,24)}

def box(origin,size):
    return mf.Manifold.cube(size).translate(origin)

def use_fixture(name):
    raw=HERE.parent
    receipt=json.loads((raw/"head-print-index.json").read_text("utf-8"))
    row=next(r for r in receipt["parts"] if r["object"]==name)
    path=raw/"STL"/(STATIONS[name]+".stl")
    assert sha256(path.read_bytes()).hexdigest()==row["sha256"]
    mesh=trimesh.load_mesh(path)
    q,t=row["native_to_bed_rotation_xyzw_and_translation_mm"]
    mesh.vertices=Rotation.from_quat(q).inv().apply(mesh.vertices-t)
    return mesh

def cleaned_shell(obj,name):
    objects=sorted(obj.decompose(),key=lambda q:q.volume(),reverse=True)
    assert objects and not any(x.volume()>1.0 for x in objects[1:]),(
        name,[(x.volume(),x.bounding_box()) for x in objects])
    return objects[0]

def clearance_models():
    """Preserve complete optical units and the real carrier, from native solids."""
    p=W/"interfaces"/"mounted-hardware-solid-triangles.json"
    raw=json.loads(p.read_text("utf-8"))
    tools={}
    for n,solids in raw.items():
        if n=="D21_Camera_OEM":
            vertices=np.asarray([p for s in solids for p in s["vertices"]])
            clouds=[vertices+v for v in ((-.22,0,0),(.28,0,0),(0,.28,0),
                                             (0,-.28,0),(0,0,.28),(0,0,-.28))]
            tools[n]=mf.Manifold.hull_points(np.concatenate(clouds))
        elif n=="D21_ToF":
            m=trimesh.Trimesh(solids[0]["vertices"],solids[0]["faces"])
            bounds=m.bounds
            tools[n]=box(tuple(bounds[0]-.24),tuple(bounds[1]-bounds[0]+.48))
        elif n=="D21_Carrier":
            s=solids[0]
            c=to_mf(trimesh.Trimesh(s["vertices"],s["faces"])).simplify(.03)
            tools[n]=mf.Manifold.batch_boolean([c]+[c.translate(v) for v in
                       ((-.22,0,0),(.22,0,0),(0,.22,0),(0,-.22,0),(0,0,.22),(0,0,-.22))],
                       mf.OpType.Add)
        else:
            # This is the measured original screw location. Preserve the
            # washer seat and existing nut pocket from the source mask.
            s=solids[0]
            tools[n]=to_mf(trimesh.Trimesh(s["vertices"],s["faces"]))
    return tools

def refine_nose(shell):
    feature=to_mf(trimesh.load_mesh(W/"Ola_Nose_Study.stl"))
    # Nose is loaded from the front along X. Geometry itself defines
    # the full insertion recess; 0.22 mm is a radial dry-fit allowance.
    peg=mf.Manifold.cylinder(6.9,2.55,2.70,44).rotate((0,90,0)).translate((-242.0,0,110.6))
    nose=feature+peg
    pocket=mf.Manifold.batch_hull([nose.translate((x,y,z)) for x,y,z in
                  [(.24,0.,0.),(0.,-.22,0.),(0.,.22,0.),(0.,0.,-.22),(0.,0.,.22),(-19.,0.,0.)]])
    shaved=shell-pocket
    return shaved,nose

def build():
    old=to_mf(use_fixture("D21_Face"))
    rear=to_mf(use_fixture("D19D_PitchBack"))
    cranium=to_mf(trimesh.load_mesh(W/"Ola_Cranium_Study.stl"))
    # Keep the original printed rim and four real bearing families.
    # The new outer surface extends across both temples, including ears.
    # This plane is hidden inside the retained cranium/pitchback overlap.
    aft_lip,_=old.split_by_plane((1,0,0),-175.)
    exterior=to_mf(trimesh.load_mesh(W/"Ola_Outer_Tool.stl"))
    original_low=old ^ box((-194.,-90.,77.),(32.5,180.,25.5))
    support=[]
    for s in (-1,1):
        y=28.4 if s>0 else -91.
        support.append(old ^ box((-186.,y,150.5),(10.6,62.6,9.)) ^ exterior)
    sculpted_back,sculpted_front=cranium.split_by_plane((1,0,0),-169.1)
    ear_tips=sculpted_back ^ (box((-169.1,-89.,207.),(16.,46.,49.)) + box((-169.1,43.,207.),(16.,46.,49.)))
    sides=box((-169.1,50.,102.),(3.2,41.,77.))+box((-169.1,-91.,102.),(3.2,41.,77.))
    temple_backing=sculpted_back ^ sides
    # The diagonal ray witness identified the yaw horn through the cheek
    # seam. At |Y|=57 the witness fits X -178.4 to -162.9 and Z 107.8..114.8.
    # Fold the baffle inwards below its supported upper rim.
    shields=[]
    for s in (-1,1):
        frame=[]
        for x,y,z0,z1,top_y in ((-183.,57.,109.,125.,66.),
                                 (-180.,57.,105.8,130.,68.),
                                 (-166.,57.,105.8,130.,68.),
                                 (-161.15,57.,107.2,124.5,63.)):
            frame.extend((x,s*(y+i),z0) for i in (-1.25,1.25))
            frame.extend((x,s*(top_y+i),z1) for i in (-1.25,1.25))
        shields.append(mf.Manifold.hull_points(np.array(frame)))
    # The accepted pitchback stays used. Keep its existing real insertion
    # corridor for the servo, CSI arch and shaped neck by retaining the
    # original rear lip, including the lead cut and both keyed seats.
    sculpted_front-=box((-190.,-92.,74.),(21.,184.,25.))
    sculpted_front-=box((-181.25,-67.,98.8),(12.2,53.,33.0))
    skin=mf.Manifold.batch_boolean([sculpted_front,aft_lip,original_low,ear_tips,temple_backing,*shields,*support],mf.OpType.Add)
    # The old lip in this strip was slightly inside the new shell.
    # Restore only the appendage side of the actual stationary interface.
    aft_relief=rear ^ box((-175.05,-89.,84.),(37.,178.,132.))
    skin=skin.simplify(.012)
    skin-=mf.Manifold.batch_boolean([aft_relief]+[aft_relief.translate(v) for v in
             ((-.19,0,0),(.19,0,0),(0,.14,0),(0,-.14,0),(0,0,.14),(0,0,-.14))],mf.OpType.Add)
    tools=clearance_models()
    for name in ("D21_Camera_OEM","D21_ToF"):
        # Lay the entire populated carrier from the rear. Longitudinal
        # clearance pockets preserve the frontal seating wall.
        physical=tools[name]
        skin-=mf.Manifold.batch_hull([physical,physical.translate((28.,0.,0.))])
    carrier=tools["D21_Carrier"]
    skin-=carrier.minkowski_sum(box((-.03,-.03,-.03),(7.6,.06,.06)))
    # The lower inside chamfer is the measured last 6 mm carrier
    # insertion conflict. It stays away from the screw and its seat.
    skin-=box((-178.12,-40.0,150.29),(2.5,12.0,1.29))
    # Sweep only the rear cover lip that actually crosses the new
    # cheek baffle during the last 5 mm of axial assembly.
    selected=rear ^ (box((-166.2,54.9,104.5),(5.5,10.2,16.8))+
                     box((-166.2,-59.6,105.),(5.5,5.,6.))+
                     box((-166.2,73.3,151.9),(5.5,3.3,6.1)))
    rear_entry=selected.minkowski_sum(box((-.14,-.20,-.20),(5.45,.40,.40)))
    skin-=rear_entry
    for name in ("D22_Back_L_Screw","D22_Back_R_Screw"):
        yy,zz=(73.,145.) if "L_" in name else (-70.,170.)
        axial=mf.Manifold.cylinder(13.,1.17,1.17,28).rotate((0,90.,0)).translate((-174.6,yy,zz))
        skin-=axial
    # Reinstate the accessible rear nut/washer pocket on the right.
    # The bearing plane stays at the source X station. The lead-in runs
    # toward the open back of the mask, along the real M2 stack axis.
    for n in ("D22_Back_R_Nut","D22_Back_R_NutWasher"):
        part=tools[n]
        opening=mf.Manifold.batch_hull([part.translate((x,y,z)) for x in (-.05,2.3)
                    for y,z in ((-.16,0.),(.16,0.),(0.,-.16),(0.,.16))])
        skin-=opening
    # Match the source washer's bearing plane; eliminate submicron
    # triangulation residue on the planar face without moving hardware.
    skin-=tools["D22_Root_R_NutWasher"].translate((0,.025,0))
    skin,nose=refine_nose(skin)
    from orbit import liners
    skin,eye_parts=liners(skin,tools)
    skin=cleaned_shell(skin,"cranium")
    nose=cleaned_shell(nose,"nose")
    from neck_shroud import neck_set
    components={"Ola_Cranium":skin,"Ola_Nose":nose,**eye_parts,**neck_set()}
    for n in COLORS:
        if n not in components:
            assert n.startswith("Ola_Ear_Inlay_")
            components[n]=to_mf(trimesh.load_mesh(W/(n.replace("Inlay_","Inlay_Study_")+".stl")))
    info={}
    for n,shape in components.items():
        assert shape.status()==mf.Error.NoError
        # Suppress method-dependent zero areas before binary STL export.
        model=to_mesh(shape.set_tolerance(.009).simplify(.015))
        if model.body_count!=1:
            contours=sorted(model.split(only_watertight=False),key=lambda q:abs(q.volume),reverse=True)
            print(n,"split STL contours",[(round(q.volume,5),q.bounds.round(2).tolist()) for q in contours],flush=True)
            assert contours[0].volume>0. and all(abs(q.volume)<3. for q in contours[1:]),n
            model=contours[0]
        model.export(W/(n+".stl"))
        info[n]={"volume_mm3":round(float(model.volume),3),"triangles":len(model.faces),
                 "bounds_mm":model.bounds.round(4).tolist()}
    (W/"final-visual-objects.json").write_text(json.dumps(COLORS)+"\n",encoding="utf-8")
    (W/"cranial-parts.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    print("Shell and actual interface",info,flush=True)

if __name__=="__main__":
    build()
