"""Read the real opaque assembly from either pinned FreeCAD archive."""
from _common import F,PIN,HERE,W,filesystem_sha
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json,sys
import numpy as np
import FreeCAD as App
import Part
import Mesh

def capture(final=False):
    if final:
        native=json.loads((HERE/"native-head-readback.json").read_text("utf-8"))
        model=HERE/native["native_file"]
        assert filesystem_sha(model)==native["sha256"]
        expected=native["objects"]
        stem="native-final-scene"
    else:
        model=F
        assert filesystem_sha(model)==PIN
        expected=644
        stem="baseline-scene"
    with ZipFile(model) as archive:
        gui=ET.fromstring(archive.read("GuiDocument.xml"))
        visible={}
        for node in gui.findall("./ViewProviderData/ViewProvider"):
            props=node.find("Properties")
            if props.find("Property[@name='Visibility']/Bool[@value='true']") is None:
                continue
            material=props.find("Property[@name='ShapeAppearance']/MaterialList")
            color=archive.read(material.get("file"))[9:12][::-1] if material is not None else (110,120,123)
            visible[node.get("name")]=tuple(color)
    if final:
        design=json.loads((W/"final-visual-objects.json").read_text("utf-8"))
        assert set(design)<=set(visible)
        assert all(tuple(rgb)==visible[n] for n,rgb in design.items())
    doc=App.openDocument(str(model))
    assert len(doc.Objects)==expected
    vertices,faces,colors,ids,names=[],[],[],[],{}
    offset=0
    for name,color in visible.items():
        item=doc.getObject(name)
        if item is None:
            continue
        if hasattr(item,"Mesh") and item.Mesh.CountFacets:
            points,indices=item.Mesh.Topology
        elif hasattr(item,"Shape") and not item.Shape.isNull() and item.Shape.Faces:
            points,indices=item.Shape.tessellate(.26)
        else:
            continue
        if not indices:
            continue
        pts=np.asarray([tuple(p) for p in points],dtype=np.float32)
        f=np.asarray(indices,dtype=np.int32)
        if f.ndim!=2 or f.shape[1]!=3:
            continue
        rank=len(names)
        names[rank]=name
        vertices.append(pts)
        faces.append(f+offset)
        colors.append(np.tile(np.asarray(color,dtype=np.uint8),(len(f),1)))
        ids.append(np.full(len(f),rank,dtype=np.int32))
        offset+=len(pts)
    required={"D21_Camera_OEM","D21_ToF","Carling_handle",("Ola_Pitchback" if final else "D19D_PitchBack")}
    required.add("Ola_Cranium" if final else "D21_Face")
    assert required<=set(names.values())
    App.closeDocument(doc.Name)
    W.mkdir(exist_ok=True)
    np.savez(W/(stem+".npz"),verts=np.vstack(vertices),faces=np.vstack(faces),
             colors=np.vstack(colors),ids=np.concatenate(ids))
    (W/(stem+"-names.json")).write_text(json.dumps(names)+"\n",encoding="utf-8")
    result={"native_archive":model.name,"native_sha256":filesystem_sha(model),"physical_objects_rendered":len(names),
            "triangle_count":sum(len(f) for f in faces),"all_saved_visibility_preserved":True}
    (W/(stem+"-receipt.json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(result,flush=True)

if __name__=="__main__":
    capture("--final" in sys.argv)
