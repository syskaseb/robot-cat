"""Replace only the changed face meshes in the pinned FreeCAD archive."""
from copy import deepcopy
from hashlib import sha256
import json
from os import environ
from pathlib import Path
from tempfile import gettempdir
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import FreeCAD as App
import Mesh

HERE=Path(__file__).resolve().parent
BASE=HERE.with_name("ola-head")
WORK=Path(gettempdir())/environ.get("OLA_PORTRAIT_WORK","robot-cat-ola-portrait")
SOURCE=BASE/"whole-cat26-ola-head.FCStd"
PIN="d12b930e5cc0b1aff213a738f54ddfcd28bf09d6fdf8236f7581f706601b77bf"
TARGET=HERE/"whole-cat26-ola-head-portrait.FCStd"

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def mesh_stub(parts):
    doc=App.newDocument("PortraitMeshes")
    repaired={}
    for name,row in parts.items():
        path=WORK/(name+".stl")
        mesh=Mesh.Mesh(str(path))
        count=mesh.CountFacets
        assert count==row["triangles"],(name,count)
        if not mesh.isSolid():
            volume=mesh.Volume
            mesh.fixIndices()
            mesh.removeDuplicatedPoints()
            mesh.removeDuplicatedFacets()
            mesh.fixDegenerations()
            mesh.harmonizeNormals()
            assert mesh.isSolid() and not mesh.hasNonManifolds(),(name,mesh.CountFacets)
            assert abs(mesh.Volume-volume)<max(.12,volume*.000025),name
            assert 0<=count-mesh.CountFacets<max(25,.005*count)
            staged=path.with_name(name+"-freecad-verified.stl")
            mesh.write(str(staged))
            mesh=Mesh.Mesh(str(staged))
            repaired[path]=staged
            row["triangles"]=mesh.CountFacets
        assert mesh.isSolid()
        doc.addObject("Mesh::Feature",name).Mesh=mesh
        row["world_sha256"]=digest(repaired.get(path,path))
    doc.recompute()
    stub=WORK/"portrait-meshes.FCStd"
    doc.saveAs(str(stub))
    App.closeDocument(doc.Name)
    return stub,repaired

def save():
    assert digest(SOURCE)==PIN
    parts_path=WORK/"parts.json"
    parts=json.loads(parts_path.read_text())
    stub,repaired=mesh_stub(parts)
    stage=WORK/TARGET.name
    colors=json.loads((WORK/"final-visual-objects.json").read_text())
    with ZipFile(SOURCE) as old, ZipFile(stub) as payload:
        xml=ET.fromstring(old.read("Document.xml"))
        before=ET.fromstring(old.read("Document.xml"))
        meshes=ET.fromstring(payload.read("Document.xml"))
        writes={}
        for name,row in parts.items():
            base=xml.find(f"./ObjectData/Object[@name='{name}']")
            new=meshes.find(f"./ObjectData/Object[@name='{name}']")
            backing=base.find("./Properties/Property[@name='Mesh']/*")
            replacement=new.find("./Properties/Property[@name='Mesh']/*")
            writes[backing.get("file")]=payload.read(replacement.get("file"))
            stamp=base.find("./Properties/Property[@name='WorldMeshSHA256']/String")
            stamp.set("value",row["world_sha256"])
        changed={n for n in parts}
        for a,b in zip(before.findall("./ObjectData/Object"),xml.findall("./ObjectData/Object")):
            if a.get("name") not in changed:
                assert ET.tostring(a)==ET.tostring(b)
        gui=ET.fromstring(old.read("GuiDocument.xml"))
        for name,color in colors.items():
            material=gui.find(f"./ViewProviderData/ViewProvider[@name='{name}']/Properties/"
                              "Property[@name='ShapeAppearance']/MaterialList")
            assert material is not None,name
            material_file=material.get("file")
            users=gui.findall(f".//MaterialList[@file='{material_file}']")
            assert len(users)==1,name
            data=bytearray(old.read(material_file))
            assert int.from_bytes(data[:4],"little")==1,name
            data[9:12]=bytes(reversed(color))
            writes[material_file]=bytes(data)
        writes["Document.xml"]=ET.tostring(xml,encoding="utf-8",xml_declaration=True)
        with ZipFile(stage,"w",compression=ZIP_DEFLATED,compresslevel=4) as result:
            for f in old.namelist():
                result.writestr(f,writes[f] if f in writes else old.read(f))
        with ZipFile(stage) as verified:
            assert verified.testzip() is None
            held=[f for f in old.namelist() if f not in writes]
            assert all(old.read(f)==verified.read(f) for f in held)
    doc=App.openDocument(str(stage))
    assert len(doc.Objects)==655
    for name,row in parts.items():
        mesh=doc.getObject(name).Mesh
        assert mesh.CountFacets==row["triangles"] and mesh.isSolid(),name
    for name in ("D21_Camera_OEM","D21_ToF","D21_Carrier","Carling_handle"):
        assert doc.getObject(name).Shape.isValid(),name
    summary={"native_file":TARGET.name,"sha256":digest(stage),"source_sha256":PIN,
             "objects":len(doc.Objects),"changed_prints":parts,
             "preserved_archive_entries":len(held),"shell_palette_rgb":colors,"physical_pass":False}
    App.closeDocument(doc.Name)
    pending=TARGET.with_suffix(".tmp")
    pending.write_bytes(stage.read_bytes())
    pending.replace(TARGET)
    for path,staged in repaired.items():
        staged.replace(path)
    parts_path.write_text(json.dumps(parts,indent=2)+"\n")
    (HERE/"native-head-readback.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(summary["sha256"],summary["objects"],len(held),flush=True)

def reopen_scene(previous=None, previous_model=None):
    import numpy as np

    current=json.loads((HERE/"native-head-readback.json").read_text())
    assert current["sha256"]==digest(TARGET)
    if previous is None:
        previous=WORK.with_name("ola-portrait-93-world")
    if previous_model is None:
        previous_model=WORK.with_name("ola-portrait-93c5875b")/TARGET.name
    prior=json.loads((previous/"native-final-scene-receipt.json").read_text())
    assert prior["native_sha256"]==digest(previous_model)
    document=App.openDocument(str(TARGET))
    assert len(document.Objects)==current["objects"]
    leaf_names=current["changed_prints"]
    with ZipFile(TARGET) as archive,ZipFile(previous_model) as locked:
        gui=ET.fromstring(archive.read("GuiDocument.xml"))
        xml=ET.fromstring(archive.read("Document.xml"))
        assert locked.read("GuiDocument.xml")==archive.read("GuiDocument.xml")
        replaced={"Document.xml"}
        for name in leaf_names:
            mesh=xml.find(f"./ObjectData/Object[@name='{name}']/Properties/Property[@name='Mesh']/*")
            color=gui.find(f"./ViewProviderData/ViewProvider[@name='{name}']/Properties/"
                           "Property[@name='ShapeAppearance']/MaterialList")
            assert tuple(archive.read(color.get("file"))[9:12][::-1])==tuple(current["shell_palette_rgb"][name])
            replaced.update((mesh.get("file"),color.get("file")))
        assert archive.namelist()==locked.namelist()
        assert all(archive.getinfo(n).CRC==locked.getinfo(n).CRC
                   for n in archive.namelist() if n not in replaced)

    known=json.loads((previous/"native-final-scene-names.json").read_text())
    by_name={name:int(i) for i,name in known.items()}
    with np.load(previous/"native-final-scene.npz") as scene:
        mask=~np.isin(scene["ids"],[by_name[name] for name in leaf_names])
        faces_base=scene["faces"][mask]
        used,compact=np.unique(faces_base,return_inverse=True)
        points=[scene["verts"][used]]
        faces=[compact.reshape(-1,3).astype(np.int32)]
        colors=[scene["colors"][mask]]
        ids=[scene["ids"][mask]]
    offset=len(points[0])
    for name,row in leaf_names.items():
        mesh=document.getObject(name).Mesh
        assert mesh.isSolid() and mesh.CountFacets==row["triangles"]
        vertices,indices=mesh.Topology
        v=np.asarray([tuple(p) for p in vertices],dtype=np.float32)
        f=np.asarray(indices,dtype=np.int32)
        points.append(v)
        faces.append(f+offset)
        ids.append(np.full(len(f),by_name[name],dtype=np.int32))
        colors.append(np.tile(current["shell_palette_rgb"][name],(len(f),1)).astype(np.uint8))
        offset+=len(v)
    App.closeDocument(document.Name)
    np.savez(WORK/"native-final-scene.npz",verts=np.vstack(points),faces=np.vstack(faces),
             ids=np.concatenate(ids),colors=np.vstack(colors))
    (WORK/"native-final-scene-names.json").write_text(json.dumps(known)+"\n")
    info={"native_archive":TARGET.name,"native_sha256":current["sha256"],
          "physical_objects_rendered":len(known),"triangle_count":sum(len(f) for f in faces),
          "all_saved_visibility_preserved":True,"identical_scene_payloads_from":prior["native_sha256"]}
    (WORK/"native-final-scene-receipt.json").write_text(json.dumps(info,indent=2)+"\n")
    print(info,flush=True)

if __name__=="__main__":
    import sys
    if "--scene" in sys.argv:
        reopen_scene()
    else:
        save()
