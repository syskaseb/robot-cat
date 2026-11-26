"""Local mechanical and optical checks for the whole head redesign."""
from pathlib import Path
from itertools import product
import json, sys
import numpy as np
from scipy.spatial.transform import Rotation
import trimesh, vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from head_surface import W, HERE, F, PIN, pin, EYES, optic_manifold, to_mf

SOURCE=W/"interfaces"
POSES=((0,0),(-20,-10),(-20,10),(20,-10),(20,10))
FIXED=("D24_ForeSkin","H19_FrontFrame_Print","D24_FrontLowerShroud")
YAW=("E19_UpperYawCover","D19D_YawSaddle","MG92B_Head_pitch")
RETAINED=("D19D_PitchBack","D21_Camera_OEM","D21_ToF","D21_Carrier","PITCH_HORN_ROOF_JOURNAL",
          "D22_Root_L_Screw","D22_Root_R_Screw","D22_Back_L_Screw","D22_Back_R_Screw")
SEATS=("Root_L","Root_R","FaceRearSeat_L","FaceRearSeat_R","RearSeat_L","RearSeat_R",
       "Back_inner_y48","Back_xrear150","Back_xforward150")
BASELINE_NAMES=("D21_Face","D19D_PitchBack")

def load_mesh(root,name):
    m=trimesh.load_mesh(root/(name+".stl"),process=True)
    return m

def pose(vertices,yaw,pitch):
    py=np.array([-159.,0.,121.])
    yz=np.array([-130.,0.,127.])
    vertices=Rotation.from_euler("y",pitch,degrees=True).apply(vertices-py)+py
    return Rotation.from_euler("z",yaw,degrees=True).apply(vertices-yz)+yz

def bbox_gap(a,b):
    span=np.maximum(a[0]-b[1],b[0]-a[1])
    return float(np.linalg.norm(np.maximum(span,0.)))

def poly(vertices,faces):
    points=vtk.vtkPoints()
    points.SetData(numpy_to_vtk(np.asarray(vertices,dtype=float),deep=True))
    cells=vtk.vtkCellArray()
    cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(faces)+1,3,dtype=np.int64),deep=True),
                  numpy_to_vtkIdTypeArray(faces.astype(np.int64).ravel(),deep=True))
    mesh=vtk.vtkPolyData()
    mesh.SetPoints(points)
    mesh.SetPolys(cells)
    return mesh

def contact(a,b):
    gap=bbox_gap(a.bounds,b.bounds)
    if gap>0.:
        return {"aabb_gap_mm":round(gap,4),"surface_pairs":0}
    # The triangle counts are a tessellated interference indicator.
    # Witness bounds identify the affected external region for inspection.
    filt=vtk.vtkCollisionDetectionFilter()
    filt.SetInputData(0,poly(a.vertices,a.faces))
    filt.SetInputData(1,poly(b.vertices,b.faces))
    filt.SetMatrix(0,vtk.vtkMatrix4x4())
    filt.SetMatrix(1,vtk.vtkMatrix4x4())
    filt.SetCollisionModeToAllContacts()
    filt.SetBoxTolerance(.00001)
    filt.SetCellTolerance(0.)
    filt.GenerateScalarsOff()
    filt.Update()
    n=filt.GetNumberOfContacts()
    report={"aabb_gap_mm":0.,"surface_pairs":n}
    if n:
        ref=filt.GetContactsOutput().GetBounds()
        report["witness_bounds_xyz_mm"]=[round(t,3) for t in ref]
    return report

def moved(x,yaw,pitch):
    return trimesh.Trimesh(vertices=pose(x.vertices,yaw,pitch),faces=x.faces,process=False)

def common(a,b):
    if bbox_gap(a.bounds,b.bounds)>0.:
        return 0.
    if a.is_volume and b.is_volume:
        c=to_mf(a)^to_mf(b)
        return round(float(c.volume()),5)
    return None

def optical_overlap(a,keepout):
    return round(float((to_mf(a)^keepout).volume()),8)

def colored_shells(root,names):
    return {n:load_mesh(root,n) for n in names}

def run(study=True):
    assert pin(F)==PIN
    print("Reading localized near-head interfaces",flush=True)
    if study:
        names=("Ola_Cranium_Study","Ola_Nose_Study","Ola_Iris_Cam","Ola_Iris_ToF","Ola_Insert_Cam","Ola_Insert_ToF")
    else:
        names=tuple(json.loads((W/"final-visual-objects.json").read_text("utf-8")))
    new=colored_shells(W,names)
    fixed=colored_shells(SOURCE,tuple(n for n in FIXED if (SOURCE/(n+".stl")).exists()))
    yaw=colored_shells(SOURCE,YAW)
    retained=colored_shells(SOURCE,tuple(n for n in (*RETAINED,*SEATS) if (SOURCE/(n+".stl")).exists()))
    optics={e[0]:optic_manifold(e,.12) for e in EYES}
    report={
        "source_sha256":PIN,"study":study,"physical_pass":False,
        "optical_keepout_margin_mm":.12,
        "changed_optical_overlaps_mm3":{n:{f:optical_overlap(o,k) for f,k in optics.items()} for n,o in new.items()},
        "interface_contacts":{},
        "pose_results":[],
    }
    print("Optics",report["changed_optical_overlaps_mm3"],flush=True)
    s=new[names[0]]
    for n,a in retained.items():
        row=contact(s,a)
        if row["surface_pairs"] or n in SEATS:
            row["overlap_mm3"]=common(s,a)
        report["interface_contacts"][n]=row
        print(n,row,flush=True)
    for y,p in POSES:
        physical={**fixed,**{n:moved(o,y,0) for n,o in yaw.items()}}
        for kind in ("move","park"):
            n=f"CSI_{kind}_{y}_{p}"
            if (SOURCE/(n+".stl")).is_file():
                physical[n]=load_mesh(SOURCE,n)
        body=moved(s,y,p)
        check={n:contact(body,o) for n,o in physical.items()}
        print(y,p,{n:v for n,v in check.items() if v["surface_pairs"]},flush=True)
        report["pose_results"].append({"yaw_deg":y,"pitch_deg":p,"against":check})
    target=(W/"rough-mechanical.json") if study else (HERE/"head-delta-checks.json")
    target.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    run("--final" not in sys.argv)
