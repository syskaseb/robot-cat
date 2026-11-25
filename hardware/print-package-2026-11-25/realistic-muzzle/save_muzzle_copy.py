"""Install the two checked print meshes in a copy of the pinned FreeCAD assembly."""
from copy import deepcopy
from hashlib import sha256
import json,os
from pathlib import Path
from tempfile import gettempdir
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED,ZipFile

import FreeCAD as App
import Mesh
import Part

OUT=Path(__file__).resolve().parent
SOURCE=OUT.parent/"s0-keyless/mounted/whole-cat25-s0-mounted.FCStd"
SOURCE_PIN="4d6055c15a85bcb78fdad51276cf4aec04fba1c269b3a499b05f2e881ae0794e"
WORK=Path(gettempdir())/"robot-cat-realistic-muzzle"
TARGET=OUT/"whole-cat25-realistic-muzzle.FCStd"
PARTS={"D21_Face":("Muzzle25_Face_Print","Pyszczek 25 | maska grafitowa"),
       "D21_Nose":("Muzzle25_Nose_Print","Pyszczek 25 | nos")}


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


def xml_doc(xml):
    return ET.tostring(xml,encoding="utf-8",xml_declaration=True)


def active_views(root):
    return {d.get("name") for d in root.findall("ViewProviderData/ViewProvider")
            if d.find("Properties/Property[@name='Visibility']/Bool[@value='true']") is not None}


def mesh_source():
    tmp=WORK/"head-mesh-payload.FCStd"
    d=App.newDocument("Muzzle25MeshSource")
    evidence=json.loads((WORK/"muzzle-model.json").read_text("utf-8"))
    for name,(key,title) in PARTS.items():
        q=Mesh.Mesh(str(WORK/(name+"-world.stl")))
        assert q.isSolid() and q.CountFacets==evidence["parts"][name]["print"]["triangles"],name
        part=d.addObject("Mesh::Feature",key)
        part.Label=title
        part.Mesh=q
        part.addProperty("App::PropertyString","SourceDesign","Provenance")
        part.SourceDesign=name+" + checked smooth outward map"
        part.addProperty("App::PropertyString","PrintFileSHA256","Provenance")
        part.PrintFileSHA256=evidence["parts"][name]["print"]["sha256"]
    d.recompute()
    d.saveAs(str(tmp))
    App.closeDocument(d.Name)
    return tmp,evidence


def install():
    assert pin(SOURCE)==SOURCE_PIN
    check=json.loads((OUT/"muzzle-delta-checks.json").read_text("utf-8"))
    assert check["native_source_sha256"]==SOURCE_PIN
    assert all(f["after"]["triangles"]==0 for k in check["rectangular_optical_keepouts_on_affected_triangles"].values()
               for f in k.values())
    assert all(not q["mask_nose_common_mm3"] for q in check["nose_AXIAL_insertion_before_after"]["new"])
    assert all(not d["triangle_contacts"] for p in check["tested_pose_contacts"] for d in p["against"].values())
    kit,evidence=mesh_source()
    stage=WORK/"whole-cat25-realistic-muzzle.FCStd"
    with ZipFile(SOURCE) as source,ZipFile(kit) as added:
        doc=ET.fromstring(source.read("Document.xml"))
        gui=ET.fromstring(source.read("GuiDocument.xml"))
        inherited_views=active_views(gui)
        gui_rows=gui.find("ViewProviderData")
        original=ET.fromstring(added.read("Document.xml"))
        incoming={n.get("name"):n for n in original.findall("ObjectData/Object")}
        current=doc.find("Objects")
        declar=original.find("Objects")
        last=max(int(n.get("id") or "0") for n in current.findall("Object"))
        entries={}
        for i,row in enumerate(declar.findall("Object"),1):
            if "id" in row.attrib:
                row.set("id",str(last+i))
            current.append(row)
        for row in declar.findall("ObjectDeps"):
            current.append(row)
        for given,(key,title) in PARTS.items():
            v=gui_rows.find(f"ViewProvider[@name='{given}']")
            v.find("Properties/Property[@name='Visibility']/Bool").set("value","false")
            provider=deepcopy(gui_rows.find("ViewProvider[@name='H19_FrontFrame_Print']"))
            provider.set("name",key)
            props=provider.find("Properties")
            original_style=v.find("Properties/Property[@name='ShapeAppearance']")
            replace=props.find("Property[@name='ShapeAppearance']")
            if replace is not None and original_style is not None:
                props.remove(replace)
                props.append(deepcopy(original_style))
            provider.find("Properties/Property[@name='Visibility']/Bool").set("value","true")
            gui_rows.append(provider)
            data=incoming[key]
            pointer=data.find("Properties/Property[@name='Mesh']/*")
            name=pointer.get("file")
            target=f"Muzzle25_{name}"
            entries[target]=added.read(name)
            pointer.set("file",target)
            doc.find("ObjectData").append(data)
        name=doc.find("Properties/Property[@name='Label']/String")
        if name is not None:
            name.set("value",TARGET.stem)
        assert len(current.findall("Object"))==646
        for node in (current,doc.find("ObjectData"),gui_rows):
            node.set("Count","646")
        assert active_views(gui)==(inherited_views-set(PARTS)|{p[0] for p in PARTS.values()})
        entries.update({"Document.xml":xml_doc(doc),"GuiDocument.xml":xml_doc(gui)})
        with ZipFile(stage,"w",compression=ZIP_DEFLATED,compresslevel=4) as target:
            for f in source.infolist():
                n=f.filename
                if n.lower().startswith("thumbnails/"):
                    continue
                target.writestr(n,entries.pop(n) if n in entries else source.read(n))
            for n,b in entries.items():
                target.writestr(n,b)
    with ZipFile(SOURCE) as source,ZipFile(stage) as result:
        assert result.testzip() is None
        unaffected=[n for n in source.namelist() if n not in ("Document.xml","GuiDocument.xml")
                    and not n.lower().startswith("thumbnails/")]
        assert all(source.read(n)==result.read(n) for n in unaffected)
    re=App.openDocument(str(stage))
    assert len(re.Objects)==646
    for name,(key,title) in PARTS.items():
        m=re.getObject(key).Mesh
        assert m.isSolid() and m.CountFacets==evidence["parts"][name]["print"]["triangles"]
    assert re.Carling_handle.Shape.isValid() and re.H19_FrontFrame_Print.Mesh.CountFacets==52742
    App.closeDocument(re.Name)
    ready=OUT/"native-copy.FCStd.tmp"
    ready.write_bytes(stage.read_bytes())
    os.replace(ready,TARGET)
    result={"native_file":TARGET.name,"native_sha256":pin(TARGET),"source_native_sha256":pin(SOURCE),
            "original_archived_payloads_identical":len(unaffected),"objects":646,
            "active_print_objects":{n:p[0] for n,p in PARTS.items()},
            "reference_BReps_retained_hidden":list(PARTS),"physical_pass":False}
    (OUT/"native-muzzle-readback.json").write_text(json.dumps(result,indent=2)+chr(10),encoding="utf-8",newline=chr(10))
    print("native output",result,flush=True)


if __name__=="__main__":
    install()
