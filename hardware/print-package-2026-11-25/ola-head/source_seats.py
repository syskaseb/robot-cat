"""Build conservative local clearances from the selected physical FreeCAD solids."""
from pathlib import Path
import json
import FreeCAD as App
from source_interfaces import SOURCE,PIN,WORK
from hashlib import sha256

HARDWARE=("D21_Camera_OEM","D21_ToF","D21_Carrier",
          "D22_Back_L_Screw","D22_Back_R_Screw","D22_Root_L_Screw","D22_Root_R_Screw",
          "D21_TOF_primary_129_24_fullM2x10","D22_Back_R_Nut","D22_Back_L_Nut",
          "D22_Root_R_NutWasher","D22_Back_L_NutWasher","D22_Back_R_NutWasher")

def run():
    assert sha256(SOURCE.read_bytes()).hexdigest()==PIN
    doc=App.openDocument(str(SOURCE))
    values={}
    board_screws=[o.Name for o in doc.Objects if o.Name.startswith(("D21_CAM_primary_","D21_TOF_primary_"))
                  and "_fullM2" in o.Name]
    for n in dict.fromkeys([*HARDWARE,*board_screws]):
        o=doc.getObject(n)
        parts=[]
        for s in o.Shape.Solids:
            points,faces=s.tessellate(.12)
            bb=s.optimalBoundingBox()
            p=[(v.x,v.y,v.z) for v in points]
            if p:
                parts.append({"vertices":p,"faces":faces,"bounds":[bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax]})
        values[n]=parts
        print(n,len(parts),[p["bounds"] for p in parts],flush=True)
    App.closeDocument(doc.Name)
    (WORK/"mounted-hardware-solid-triangles.json").write_text(json.dumps(values)+"\n",encoding="utf-8")
if __name__=="__main__":
    run()
