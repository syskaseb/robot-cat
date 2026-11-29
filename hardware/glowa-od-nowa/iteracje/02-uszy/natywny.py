"""Insert the two closed FreeCAD meshes and update the three ear construction sketches."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from xml.etree import ElementTree as ET
import zipfile

import FreeCAD as App
import Mesh
import Part
import Sketcher


def build(source, world, rails, dest):
    if dest.exists() or hashlib.sha256(source.read_bytes()).hexdigest() != 'ffa7eae71022c6d0477155bf14fb0f67e5289208e0289cd3b2edef15c14ef675':
        raise ValueError('Wymagany bazowy I1 i nowy plik wynikowy.')
    curves = json.loads(rails.read_text(encoding='utf8'))
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        saved = Path(temp) / 'dawca.FCStd'
        doc = App.openDocument(str(source.resolve()))
        for name in ('Maska', 'Potylica'):
            mesh = Mesh.Mesh(str((world / (name + '.stl')).resolve()))
            if not mesh.isSolid() or mesh.countComponents() != 1:
                raise ValueError(name)
            doc.getObject(name).Mesh = mesh
        for name, edges in curves.items():
            sk = doc.getObject('Szkic_' + name)
            for idx in reversed(range(sk.GeometryCount)):
                sk.delGeometry(idx)
            for edge in edges:
                pts = [App.Vector(float(x), float(y), 0) for x,y in edge['punkty']]
                geom = Part.LineSegment(*pts) if edge['rodzaj']=='line' else Part.Arc(*pts)
                i = sk.addGeometry(geom,False)
                sk.addConstraint(Sketcher.Constraint('Block',i))
        doc.recompute()
        doc.saveAs(str(saved))
        App.closeDocument(doc.Name)
        with zipfile.ZipFile(saved) as donor, zipfile.ZipFile(source) as base:
            orig = ET.fromstring(base.read('Document.xml'))
            updated = ET.fromstring(donor.read('Document.xml'))
            payload = {}
            for name in ('Maska','Potylica',*('Szkic_'+n for n in curves)):
                path = "ObjectData/Object[@name='" +name+ "']/Properties"
                old, new = orig.find(path), updated.find(path)
                keys = ('Mesh',) if name in ('Maska','Potylica') else ('Geometry','Constraints','Shape')
                for key in keys:
                    prop = "Property[@name='"+key+"']"
                    a,b = old.find(prop),copy.deepcopy(new.find(prop))
                    for dest_item, src_item in zip(a.iter(),b.iter()):
                        if dest_item.get('file'):
                            payload[dest_item.get('file')] = donor.read(src_item.get('file'))
                            src_item.set('file',dest_item.get('file'))
                    idx=list(old).index(a)
                    old.remove(a)
                    old.insert(idx,b)
            payload['Document.xml']=ET.tostring(orig, encoding='utf-8',xml_declaration=True)
            pending=Path(temp)/'wynik.FCStd'
            with zipfile.ZipFile(pending,'w') as result:
                for info in base.infolist():
                    result.writestr(copy.copy(info),payload[info.filename] if info.filename in payload else base.read(info))
            with zipfile.ZipFile(pending) as result:
                if result.testzip(): raise ValueError('CRC')
            pending.replace(dest)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:5]))
