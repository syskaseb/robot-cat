"""Replace two external FreeCAD meshes and the nose finish in the pinned I8 assembly."""
import sys,copy,zipfile,hashlib,tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
import FreeCAD as A, Mesh

NAMES=('Maska','Nos')
def entries(z):
    root=ET.fromstring(z.read('Document.xml'))
    return {n:root.find("ObjectData/Object[@name='%s']/Properties/Property[@name='Mesh']/Mesh"%n).get('file') for n in NAMES}
def save(base,world,out):
    if out.exists():raise FileExistsError(out)
    if hashlib.sha256(base.read_bytes()).hexdigest()!='b6a708cf0d8c0264098a9d73c60295c3cabb0947a2d37490a10c1a833b4bf947':
        raise ValueError('Wymagany zapis I8 z d5632309.')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=world) as tmp:
        baseline=A.openDocument(str(base.resolve()))
        inverse={n:baseline.getObject(n).getGlobalPlacement().inverse() for n in NAMES}
        A.closeDocument(baseline.Name)
        d=A.newDocument('StokI9')
        for n in NAMES:
            mesh=Mesh.Mesh(str((world/(n+'.stl')).resolve()))
            vertices,faces=mesh.Topology
            o=d.addObject('Mesh::Feature',n)
            o.Mesh=Mesh.Mesh(([inverse[n].multVec(p) for p in vertices],faces))
            if not o.Mesh.isSolid() or o.Mesh.hasNonManifolds() or o.Mesh.countComponents()!=1:raise ValueError(n)
        donor=Path(tmp)/'dwie.FCStd';d.recompute();d.saveAs(str(donor.resolve()));A.closeDocument(d.Name)
        with zipfile.ZipFile(donor) as src,zipfile.ZipFile(base) as old:
            a,b=entries(src),entries(old);changed={b[n]:src.read(a[n]) for n in NAMES}
            gui=ET.fromstring(old.read('GuiDocument.xml'))
            name=gui.find(".//ViewProvider[@name='Nos']//Property[@name='ShapeAppearance']/MaterialList").get('file')
            mat=bytearray(old.read(name));assert int.from_bytes(mat[:4],'little')==1
            mat[9:12]=bytes((43,48,57));changed[name]=bytes(mat)
            with zipfile.ZipFile(out,'w') as new:
                for info in old.infolist():new.writestr(copy.copy(info),changed[info.filename] if info.filename in changed else old.read(info))
            with zipfile.ZipFile(out) as new:
                if new.testzip() or [n for n in old.namelist() if n not in changed and new.getinfo(n).CRC!=old.getinfo(n).CRC]:
                    raise ValueError('Zmieniona zawartość poza zakresem noska')
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
