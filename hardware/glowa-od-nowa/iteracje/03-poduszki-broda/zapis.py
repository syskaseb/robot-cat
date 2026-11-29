"""Serialize the renewed mask in FreeCAD and keep the other assembly entries byte-identical."""
from pathlib import Path
import copy,hashlib,sys,tempfile,zipfile
from xml.etree import ElementTree as ET
import FreeCAD as App
import Mesh


def entry(archive):
    root=ET.fromstring(archive.read('Document.xml'))
    return root.find("ObjectData/Object[@name='Maska']/Properties/Property[@name='Mesh']/Mesh").get('file')


def build(source,mesh,dest):
    if dest.exists() or hashlib.sha256(source.read_bytes()).hexdigest()!='1a1f06d6badd30f7534ec289a7d5abedbdfd4ac23fa9223c30a0f2f65831873a':
        raise ValueError('Wymagane są zapisany I2 oraz nowy plik wyjściowy.')
    dest.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        model=App.newDocument('Poduszki')
        ob=model.addObject('Mesh::Feature','Maska')
        ob.Mesh=Mesh.Mesh(str(mesh.resolve()))
        if not ob.Mesh.isSolid() or ob.Mesh.countComponents()!=1 or ob.Mesh.hasNonManifolds(): raise ValueError('Maska')
        model.recompute()
        donor=Path(folder)/'maska.FCStd'
        model.saveAs(str(donor.resolve()));App.closeDocument(model.Name)
        pending=Path(folder)/'wynik.FCStd'
        with zipfile.ZipFile(donor) as rebuilt,zipfile.ZipFile(source) as baseline:
            key=entry(baseline)
            blob=rebuilt.read(entry(rebuilt))
            with zipfile.ZipFile(pending,'w') as result:
                for info in baseline.infolist():
                    result.writestr(copy.copy(info),blob if info.filename==key else baseline.read(info))
            with zipfile.ZipFile(pending) as result:
                if result.testzip() or any(result.read(n)!=baseline.read(n) for n in baseline.namelist() if n!=key):
                    raise ValueError('Niespójny zapis')
        pending.replace(dest)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:4]))
