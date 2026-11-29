"""Replace the two FreeCAD-serialized meshes in the pinned I4 assembly."""
import sys,copy,zipfile,hashlib,tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
import FreeCAD as A, Mesh

NAMES=('Potylica','Oslona_Yaw')
def entries(z):
    root=ET.fromstring(z.read('Document.xml'))
    return {n:root.find("ObjectData/Object[@name='%s']/Properties/Property[@name='Mesh']/Mesh"%n).get('file') for n in NAMES}
def save(base,world,out):
    if out.exists():raise FileExistsError(out)
    if hashlib.sha256(base.read_bytes()).hexdigest()!='225b9887e21c1723959e687949a0afd528bc9cd0430dc9d384f94e90286e3a92':
        raise ValueError('Wymagany zapis I4 z a1d1b6b3.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=world) as tmp:
        d=A.newDocument('ZakladkaI5')
        for n in NAMES:
            o=d.addObject('Mesh::Feature',n);o.Mesh=Mesh.Mesh(str((world/(n+'.stl')).resolve()))
            if not o.Mesh.isSolid() or o.Mesh.hasNonManifolds() or o.Mesh.countComponents()!=1:raise ValueError(n)
        donor=Path(tmp)/'dwie.FCStd';d.recompute();d.saveAs(str(donor.resolve()));A.closeDocument(d.Name)
        with zipfile.ZipFile(donor) as src,zipfile.ZipFile(base) as old:
            a,b=entries(src),entries(old);changed={b[n]:src.read(a[n]) for n in NAMES}
            with zipfile.ZipFile(out,'w') as new:
                for info in old.infolist():new.writestr(copy.copy(info),changed[info.filename] if info.filename in changed else old.read(info))
            with zipfile.ZipFile(out) as new:
                if new.testzip() or [n for n in old.namelist() if n not in changed and new.getinfo(n).CRC!=old.getinfo(n).CRC]:
                    raise ValueError('Zmieniona zawartość poza dwiema powłokami')
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
