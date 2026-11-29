"""Save FreeCAD meshes and native facet colours in the approved I9 assembly."""
from pathlib import Path
from xml.etree import ElementTree as ET
import copy,hashlib,json,sys,tempfile,zipfile
import numpy as np
import FreeCAD as App, Mesh
from wykonczenie import colours,WARM
PIN='17e870927da7d7baa4dffedb9b5b0439a5b0c84eefe30c53263ccc002b7533e6'
def props(doc,n):
    return doc.find(f"ObjectData/Object[@name='{n}']/Properties")
def meshfile(node):
    return node.find("Property[@name='Mesh']/Mesh").get('file')
def save(base,world,out):
    if out.exists() or hashlib.sha256(base.read_bytes()).hexdigest()!=PIN:raise ValueError('Wymagane I9 i nowy plik.')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=world) as tmp, zipfile.ZipFile(base) as src:
        dx=ET.fromstring(src.read('Document.xml'));gui=ET.fromstring(src.read('GuiDocument.xml'))
        d=App.newDocument('KopulaI10');names=['Maska','Potylica'];counts={}
        for n in names:
            a=np.load(world/(n+'.npz'));v,f=a['v'],a['f']
            o=d.addObject('Mesh::Feature',n)
            o.Mesh=Mesh.Mesh(([App.Vector(*p) for p in v.tolist()],[tuple(t) for t in f.tolist()]))
            if not o.Mesh.isSolid() or o.Mesh.countComponents()!=1 or o.Mesh.hasNonManifolds():raise ValueError(n)
            view=gui.find(f".//ViewProvider[@name='{n}']")
            key=view.find(".//Property[@name='ShapeAppearance']/MaterialList").get('file')
            dark=np.array(list(src.read(key)[9:12][::-1]),dtype='uint8')
            u,t=o.Mesh.Topology;u=np.array([tuple(p) for p in u]);t=np.asarray(t)
            paint=(colours(u,t,dark)==WARM).all(1)
            counts[n]=int(paint.sum())
            if paint.any():
                o.addProperty('App::PropertyColorList','Wykonczenie','Powierzchnia')
                pigment=tuple(WARM.astype(float)/255);graphite=tuple(dark.astype(float)/255)
                o.Wykonczenie=[pigment if y else graphite for y in paint]
                view.find(".//Property[@name='Coloring']/Bool").set('value','true')
        d.recompute();donor=Path(tmp)/'m.FCStd';d.saveAs(str(donor));App.closeDocument(d.Name)
        with zipfile.ZipFile(donor) as sod:
            donor_xml=ET.fromstring(sod.read('Document.xml'));updates={};extra={}
            for n in names:
                old=props(dx,n);new=props(donor_xml,n)
                updates[meshfile(old)]=sod.read(meshfile(new))
                if counts[n]:
                    prop=copy.deepcopy(new.find("Property[@name='Wykonczenie']"))
                    tag=next(t for t in prop.iter() if t.get('file'))
                    dest='I10_'+n+'_kolor';extra[meshfile(old)]=(dest,sod.read(tag.get('file')));tag.set('file',dest)
                    old.append(prop);old.set('Count',str(int(old.get('Count'))+1))
            updates['Document.xml']=ET.tostring(dx,encoding='utf-8',xml_declaration=True)
            updates['GuiDocument.xml']=ET.tostring(gui,encoding='utf-8',xml_declaration=True)
            with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
                for info in src.infolist():
                    z.writestr(copy.copy(info),updates[info.filename] if info.filename in updates else src.read(info))
                    if info.filename in extra:z.writestr(*extra[info.filename])

    with zipfile.ZipFile(out) as z:assert not z.testzip()
    print('Barwione fasety:',counts,flush=True)
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
