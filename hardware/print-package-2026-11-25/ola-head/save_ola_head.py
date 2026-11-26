"""Install the checked print geometry in a pinned FreeCAD assembly copy."""
from _common import F, PIN, HERE, W, filesystem_sha
from copy import deepcopy
import json
import os
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import FreeCAD as App
import Mesh
import Part

TARGET=HERE/"whole-cat26-ola-head.FCStd"
RETIRED={"D21_Face":"Ola_Cranium","D21_Ear_L":None,"D21_Ear_R":None,
         "D21_Ear_Inset_L":"Ola_Ear_Inlay_L","D21_Ear_Inset_R":"Ola_Ear_Inlay_R",
         "E19_UpperYawCover":"Ola_Neck_Sleeve","D19D_PitchBack":"Ola_Pitchback","D24_ForeSkin":"Ola_Fore_Collar","D21_Nose":"Ola_Nose",
         "D21_Rim_Cam":"Ola_Iris_Cam","D21_Rim_ToF":"Ola_Iris_ToF",
         "D21_Insert_Cam":"Ola_Insert_Cam","D21_Insert_ToF":"Ola_Insert_ToF"}
LABELS={"Ola_Fore_Collar":"Przód tułowia | zintegrowane gniazdo karku","Ola_Neck_Sleeve":"Kark | ruchoma osłona na siodle yaw",
        "Ola_Pitchback":"Głowa | tył czaszki z okapem nad taśmą",
        "Ola_Ear_Inlay_L":"Ucho L | wkładka małżowiny",
        "Ola_Ear_Inlay_R":"Ucho P | wkładka małżowiny",
        "Ola_Cranium":"Głowa Oli | czaszka z uszami i mocowaniami",
        "Ola_Nose":"Głowa Oli | nos z kołkiem",
        "Ola_Iris_Cam":"Głowa Oli | bursztynowy pierścień kamery",
        "Ola_Iris_ToF":"Głowa Oli | bursztynowy pierścień ToF",
        "Ola_Insert_Cam":"Głowa Oli | oprawa kamery z oknem",
        "Ola_Insert_ToF":"Głowa Oli | oprawa ToF z oknem"}

def xml_bytes(root):
    return ET.tostring(root,encoding="utf-8",xml_declaration=True)

def visible(root):
    return {v.get("name") for v in root.findall("ViewProviderData/ViewProvider")
            if v.find("Properties/Property[@name='Visibility']/Bool[@value='true']") is not None}

def part_mesh_project(parts):
    target=W/"ola-mesh-payload.FCStd"
    d=App.newDocument("OlaHeadPayload")
    for name,row in parts.items():
        stl=W/(name+".stl")
        m=Mesh.Mesh(str(stl))
        raw=m.CountFacets
        assert raw==row["triangles"],name
        original_volume=m.Volume
        if not m.isSolid():
            # Binary STL quantization can collapse short Boolean edges.
            # Apply FreeCAD's standard degenerate-facet repair, and
            # recheck the actual replacement file before packaging.
            m.fixIndices()
            m.removeDuplicatedPoints()
            m.removeDuplicatedFacets()
            m.fixDegenerations()
            m.harmonizeNormals()
            assert m.isSolid() and not m.hasNonManifolds(),(name,raw,m.CountFacets)
            assert abs(m.Volume-original_volume)<max(.12,original_volume*.000025),(name,original_volume,m.Volume)
            assert 0<=raw-m.CountFacets<max(25,.005*raw)
            staged=W/(name+"-repaired.stl")
            m.write(str(staged))
            os.replace(staged,stl)
            m=Mesh.Mesh(str(stl))
            row["freecad_repaired_degenerate_facets"]=raw-m.CountFacets
            row["triangles"]=m.CountFacets
        assert m.isSolid() and m.CountFacets==row["triangles"],name
        o=d.addObject("Mesh::Feature",name)
        o.Mesh=m
        o.Label=LABELS[name]
        o.addProperty("App::PropertyString","NativeSourceSHA256","Pochodzenie")
        o.NativeSourceSHA256=PIN
        o.addProperty("App::PropertyString","WorldMeshSHA256","Pochodzenie")
        o.WorldMeshSHA256=filesystem_sha(W/(name+".stl"))
    d.recompute()
    d.saveAs(str(target))
    App.closeDocument(d.Name)
    return target

def write_copy(parts,kit,stage):
    with ZipFile(F) as source, ZipFile(kit) as added:
        doc=ET.fromstring(source.read("Document.xml"))
        gui=ET.fromstring(source.read("GuiDocument.xml"))
        inherited=visible(gui)
        new_meshes=ET.fromstring(added.read("Document.xml"))
        data={n.get("name"):n for n in new_meshes.findall("ObjectData/Object")}
        rows=gui.find("ViewProviderData")
        objects=doc.find("Objects")
        payload=doc.find("ObjectData")
        last=max(int(q.get("id") or "0") for q in objects.findall("Object"))
        origin=new_meshes.find("Objects")
        new_payloads={}
        for i,n in enumerate(origin.findall("Object"),1):
            if "id" in n.attrib:
                n.set("id",str(last+i))
            objects.append(n)
        for n in origin.findall("ObjectDeps"):
            objects.append(n)
        for old,new in RETIRED.items():
            prev=rows.find(f"ViewProvider[@name='{old}']")
            prev.find("Properties/Property[@name='Visibility']/Bool").set("value","false")
        colors=json.loads((W/"final-visual-objects.json").read_text("utf-8"))
        for new in parts:
            provider=deepcopy(rows.find("ViewProvider[@name='H19_FrontFrame_Print']"))
            provider.set("name",new)
            dest=provider.find("Properties")
            appearance=dest.find("Property[@name='ShapeAppearance']/MaterialList")
            material=bytearray(source.read(appearance.get("file")))
            assert int.from_bytes(material[:4],"little")==1
            material[9:12]=bytes(reversed(colors[new]))
            matname="Material_"+new
            new_payloads[matname]=bytes(material)
            appearance.set("file",matname)
            dest.find("Property[@name='Visibility']/Bool").set("value","true")
            rows.append(provider)
            item=data[new]
            p=item.find("Properties/Property[@name='Mesh']/*")
            initial=p.get("file")
            internal=f"{new}_{initial}"
            new_payloads[internal]=added.read(initial)
            p.set("file",internal)
            payload.append(item)
        label=doc.find("Properties/Property[@name='Label']/String")
        if label is not None:
            label.set("value",TARGET.stem)
        count=len(objects.findall("Object"))
        assert count==644+len(parts)
        for n in (objects,payload,rows):
            n.set("Count",str(count))
        assert visible(gui)==(inherited-set(RETIRED)|set(parts))
        docs={"Document.xml":xml_bytes(doc),"GuiDocument.xml":xml_bytes(gui)}
        with ZipFile(stage,"w",compression=ZIP_DEFLATED,compresslevel=4) as out:
            for n in source.namelist():
                if not n.lower().startswith("thumbnails/"):
                    out.writestr(n,docs.pop(n) if n in docs else source.read(n))
            for n,body in new_payloads.items():
                out.writestr(n,body)

def install():
    assert filesystem_sha(F)==PIN
    parts=json.loads((W/"cranial-parts.json").read_text("utf-8"))
    kit=part_mesh_project(parts)
    (W/"cranial-parts.json").write_text(json.dumps(parts,indent=2)+"\n",encoding="utf-8")
    stage=W/TARGET.name
    write_copy(parts,kit,stage)
    with ZipFile(F) as source,ZipFile(stage) as result:
        assert result.testzip() is None
        unaffected=[n for n in source.namelist()
                    if n not in ("Document.xml","GuiDocument.xml") and not n.lower().startswith("thumbnails/")]
        assert all(source.read(n)==result.read(n) for n in unaffected)
    d=App.openDocument(str(stage))
    count=len(d.Objects)
    assert count==644+len(parts)
    for name,row in parts.items():
        m=d.getObject(name).Mesh
        assert m.isSolid() and m.CountFacets==row["triangles"],name
    for name in ("D19D_PitchBack","D21_Carrier","D21_Camera_OEM","D21_ToF","Carling_handle"):
        assert d.getObject(name).Shape.isValid(), name
    App.closeDocument(d.Name)
    new=TARGET.with_suffix(".FCStd.tmp")
    new.write_bytes(stage.read_bytes())
    os.replace(new,TARGET)
    receipt={"native_file":TARGET.name,"sha256":filesystem_sha(TARGET),"source_sha256":PIN,
             "original_archived_payloads_identical":len(unaffected),"objects":count,
             "active_print_names":list(parts),"source_prints_retired":RETIRED,
             "model_closed_after_readback":True,"physical_pass":False}
    (HERE/"native-head-readback.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(receipt,flush=True)

if __name__=="__main__":
    install()
