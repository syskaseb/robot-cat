"""Serialize three Mesh::Feature payloads in FreeCAD, including its native per-facet colour list."""
from pathlib import Path
from xml.etree import ElementTree as ET
import copy,hashlib,json,sys,zipfile
import numpy as np
import FreeCAD as A, Mesh
from podzial import painted

def node(root,name):
    return root.find("ObjectData/Object[@name='%s']/Properties"%name)

def meshfile(props):
    return props.find("Property[@name='Mesh']/Mesh").get('file')

def save(original,work,dest):
    if hashlib.sha256(original.read_bytes()).hexdigest()!='451527a99c6bba64e02d88d8e4437a1da7acab888d974ac429026782a8353a39':
        raise ValueError('Wymagana maska I3.')
    frames=json.loads((work/'osie.json').read_text())
    with zipfile.ZipFile(original) as base:
        docxml=ET.fromstring(base.read('Document.xml'))
        gui=ET.fromstring(base.read('GuiDocument.xml'))
        doc=A.newDocument('Oczodol')
        names=('Maska','Oko_Cam','Oko_ToF')
        for name in names:
            o=doc.addObject('Mesh::Feature',name)
            o.Mesh=Mesh.Mesh(str((work/(name+'.stl')).resolve()))
            if not o.Mesh.isSolid() or o.Mesh.hasNonManifolds() or o.Mesh.countComponents()!=1:
                raise ValueError(name)
            if name!='Maska':
                p=gui.find(".//ViewProvider[@name='%s']"%name)
                material=p.find(".//Property[@name='ShapeAppearance']/MaterialList").get('file')
                dark=tuple(base.read(material)[i]/255 for i in (11,10,9))
                v,f=o.Mesh.Topology
                keep=painted(np.array([tuple(t) for t in v]),np.asarray(f),*map(np.array,frames[name[4:]]))
                amber=tuple(i/255 for i in (171,110,53))
                o.addProperty('App::PropertyColorList','Wykonczenie','Powierzchnia')
                o.Wykonczenie=[amber if flag else dark for flag in keep]
                p.find(".//Property[@name='Coloring']/Bool").set('value','true')
        doc.recompute()
        A.ParamGet('User parameter:BaseApp/Preferences/Document').SetBool('CreateBackupFiles',False)
        native=work/'trzy.FCStd';doc.saveAs(str(native.resolve()));A.closeDocument(doc.Name)
        extras={};replace={}
        with zipfile.ZipFile(native) as donor:
            dr=ET.fromstring(donor.read('Document.xml'))
            for name in names:
                props=node(docxml,name);other=node(dr,name)
                replace[meshfile(props)]=donor.read(meshfile(other))
                if name!='Maska':
                    prop=copy.deepcopy(other.find("Property[@name='Wykonczenie']"))
                    filetag=next(t for t in prop.iter() if t.get('file'))
                    new='I4_'+name+'_Kolory'
                    extras[meshfile(props)]=(new,donor.read(filetag.get('file')))
                    filetag.set('file',new)
                    props.append(prop);props.set('Count',str(int(props.get('Count'))+1))
        replace['Document.xml']=ET.tostring(docxml,encoding='utf-8',xml_declaration=True)
        replace['GuiDocument.xml']=ET.tostring(gui,encoding='utf-8',xml_declaration=True)
        with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for info in base.infolist():
                z.writestr(copy.copy(info),replace.get(info.filename) if info.filename in replace else base.read(info))
                if info.filename in extras:z.writestr(*extras[info.filename])

    with zipfile.ZipFile(dest) as z:
        if z.testzip():raise ValueError('CRC')
if __name__=='__main__': save(*map(Path,sys.argv[1:4]))
