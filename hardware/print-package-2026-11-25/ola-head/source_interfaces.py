"""Extract only the moving head interface from the pinned assembled FreeCAD file."""
from pathlib import Path
from tempfile import gettempdir
from hashlib import sha256
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json, sys

import FreeCAD as App
import Part
import Mesh
import MeshPart

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"s0-keyless/mounted/whole-cat25-s0-mounted.FCStd"
PIN="4d6055c15a85bcb78fdad51276cf4aec04fba1c269b3a499b05f2e881ae0794e"
WORK=Path(gettempdir())/"robot-cat-ola-head"/"interfaces"
WORK.mkdir(exist_ok=True,parents=True)
DESIGN=HERE.parents[1]/"cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure"
NAMES=("D21_Face","D19D_PitchBack","D21_Carrier","D21_Camera_OEM","D21_ToF",
       "D22_Root_L_Screw","D22_Root_R_Screw","D22_Root_L_Nut","D22_Root_R_Nut",
       "D22_Root_L_Driver","D22_Root_R_Driver",
       "D22_Back_L_Screw","D22_Back_R_Screw","D22_Back_L_Driver","D22_Back_R_Driver",
       "D22_FFC_Moving","D22_FFC_Parked","E19_UpperYawCover","D19D_YawSaddle",
       "MG92B_Head_pitch","PITCH_HORN_ROOF_JOURNAL","D24_FrontLowerShroud","D24_ForeSkin",
       "H19_FrontFrame_Print")
V=App.Vector

def mesh(s):
    return MeshPart.meshFromShape(Shape=s,LinearDeflection=.22,AngularDeflection=.26,Relative=False)

def read_interfaces():
    assert sha256(SOURCE.read_bytes()).hexdigest()==PIN
    doc=App.openDocument(str(SOURCE))
    fixtures={}
    for n in NAMES:
        o=doc.getObject(n)
        if o is None:
            print("Missing name",n,flush=True)
            continue
        if hasattr(o,"Shape"):
            s=o.Shape
            if not s.isNull():
                m=mesh(s)
                fixtures[n]=s.copy()
        elif hasattr(o,"Mesh"):
            m=o.Mesh
        else:
            continue
        m.write(str(WORK/(n+".stl")))
    side={}
    for name in ('F19_Field_MG_pitch','F19_Field_MG_yaw','C19_HeadFactory250Pair','C19_ToFLeadSet',
                 'G19_Group_JRP','G19_Group_JRY','D21_ToF_Lead_Prototype','PITCH_SHAFT_FRAME_POSITIVE_CROSSPIN_full_screw'):
        shape=doc.getObject(name).Shape
        b=shape.BoundBox
        side[name]=dict(bbox=[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax],solids=len(shape.Solids))
        if shape.Faces:
            mesh(shape).write(str(WORK/(name+'.stl')))
        else:
            side[name]['edge_points']=[[[v.x,v.y,v.z] for v in e.discretize(Deflection=.12)] for e in shape.Edges]
    (WORK/'side-occupied.json').write_text(json.dumps(side))
    App.closeDocument(doc.Name)
    return fixtures

def box(x,y,z,a,b,c):
    return Part.makeBox(a,b,c,V(x,y,z))

def out(n,s):
    assert not s.isNull() and s.isValid(),n
    mesh(s).write(str(WORK/(n+".stl")))
    print(n,round(s.Volume,3),len(s.Solids),s.BoundBox,flush=True)

def localized(src):
    b=src["D19D_PitchBack"]
    f=src["D21_Face"]
    replay=[("Back_inner_y48",b.common(box(-170,-48,65,49,96,160))),
            ("Back_xrear150",b.common(box(-150,-100,65,35,200,160))),
            ("Back_xforward150",b.common(box(-176,-100,65,26,200,170)))]
    for sign,side in ((1,"L"),(-1,"R")):
        root=box(-186.,28.4 if sign>0 else -91.,150.5,10.,62.6,9.)
        y,z=(73.,145.) if sign>0 else (-70.,170.)
        rear_station=box(-170.1,y-5.4,z-7.7,14.8,10.8,15.4)
        face_axial=box(-172.0,y-5.4,z-7.7,11.0,10.8,15.4)
        replay.extend(((f"Root_{side}",f.common(root)),(f"RearSeat_{side}",b.common(rear_station)),
                       (f"FaceRearSeat_{side}",f.common(face_axial))))
    for name,shape in replay:
        out(name,shape)

if __name__=="__main__":
    src=read_interfaces()
    localized(src)
    if "--csi" in sys.argv:
        sys.path.insert(0,str(DESIGN/"day22-head-first-fit"))
        import csi
        receipts=[]
        for y,p in csi.POSES:
            moving,detail,parked,park_detail=csi.installed(y,p)
            out(f"CSI_move_{y}_{p}",csi.occupied_exact_compound(moving))
            out(f"CSI_park_{y}_{p}",csi.occupied_exact_compound(parked))
            receipts.append({"yaw_deg":y,"pitch_deg":p,"moving":detail,"parked":park_detail})
        (WORK/"CSI-pose-properties.json").write_text(json.dumps(receipts,indent=2)+"\n",encoding="utf-8")
