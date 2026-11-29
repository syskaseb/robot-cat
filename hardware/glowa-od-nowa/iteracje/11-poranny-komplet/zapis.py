"""Transplant the new painted mask into the pinned I10 assembly, retaining native ZIP order."""
from pathlib import Path
from xml.etree import ElementTree as ET
import tempfile,zipfile,hashlib,sys,copy
import numpy as np, FreeCAD as A, Mesh
from wykonczenie import colours,WARM
PIN='0589913b5c60b2cd6de9497862d9a2ee7ea206a2176a1ffed9eef709ec7da6de'
def prop(root,name):
    return root.find(".//ObjectData/Object[@name='Maska']/Properties/Property[@name='%s']"%name)
def payload(root,name):
    return next(k.get('file') for k in prop(root,name).iter() if k.get('file'))
def save(base,world,out):
    if out.exists() or hashlib.sha256(base.read_bytes()).hexdigest()!=PIN:raise ValueError('Użyj I10 i nowej nazwy.')
    out.parent.mkdir(exist_ok=True,parents=True)
    a=np.load(world/'Maska.npz')
    with tempfile.TemporaryDirectory(dir=world) as tmp,zipfile.ZipFile(base) as src:
        dx=ET.fromstring(src.read('Document.xml'))
        gui=ET.fromstring(src.read('GuiDocument.xml'))
        tag=gui.find(".//ViewProvider[@name='Maska']//Property[@name='ShapeAppearance']/MaterialList")
        dark=np.array(list(src.read(tag.get('file'))[9:12][::-1]),dtype='uint8')
        d=A.newDocument('PoduszkiI11');o=d.addObject('Mesh::Feature','Maska')
        o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in a['v'].tolist()],[tuple(t) for t in a['f'].tolist()]))
        if not o.Mesh.isSolid() or o.Mesh.countComponents()!=1 or o.Mesh.hasNonManifolds():raise ValueError('Maska')
        pts,tris=o.Mesh.Topology
        rgb=colours(np.array([tuple(p) for p in pts]),np.asarray(tris),dark)
        ink=tuple(WARM.astype(float)/255);body=tuple(dark.astype(float)/255)
        o.addProperty('App::PropertyColorList','Wykonczenie','Powierzchnia')
        o.Wykonczenie=[ink if p else body for p in (rgb==WARM).all(1)]
        donor=Path(tmp)/'m.FCStd';d.recompute();d.saveAs(str(donor));A.closeDocument(d.Name)
        with zipfile.ZipFile(donor) as so,zipfile.ZipFile(out,'w') as target:
            new=ET.fromstring(so.read('Document.xml'))
            changes={payload(dx,k):so.read(payload(new,k)) for k in ('Mesh','Wykonczenie')}
            for info in src.infolist():
                target.writestr(copy.copy(info),changes[info.filename] if info.filename in changes else src.read(info))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
