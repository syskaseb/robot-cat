from pathlib import Path
import copy,sys,zipfile,tempfile,hashlib
from xml.etree import ElementTree as ET
import FreeCAD as A,Mesh
import numpy as np
def save(src,geometry,out):
    if out.exists():raise ValueError(out)
    def key(root,n,p):
        return next(k.get('file') for k in root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='{p}']").iter() if k.get('file'))
    with tempfile.TemporaryDirectory(dir=geometry) as tmp,zipfile.ZipFile(src) as old:
        root=ET.fromstring(old.read('Document.xml'));doc=A.newDocument('Muszle');updates={}
        for n in ('Maska','Potylica'):
            a=np.load(geometry/(n+'.npz'));v,f=a['v'],a['f'];o=doc.addObject('Mesh::Feature',n)
            o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in v.tolist()],[tuple(t) for t in f.tolist()]))
            if not(o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds()):raise ValueError((n,o.Mesh.isSolid(),o.Mesh.countComponents(),o.Mesh.hasNonManifolds()))
            vv,ff=o.Mesh.Topology;assert np.array_equal(np.array([tuple(p) for p in vv],dtype='f')[ff],v[f])
            name=key(root,n,'Wykonczenie');raw=old.read(name);count=int.from_bytes(raw[:4],'little')
            colors=np.frombuffer(raw[4:],dtype=np.uint8).reshape(count,-1);updates[name]=len(f).to_bytes(4,'little')+np.load(geometry/(n+'-rgba.npy')).tobytes()
        donor=Path(tmp)/'ear.FCStd';doc.recompute();doc.saveAs(str(donor));A.closeDocument(doc.Name)
        with zipfile.ZipFile(donor) as other:
            dx=ET.fromstring(other.read('Document.xml'))
            for n in ('Maska','Potylica'):updates[key(root,n,'Mesh')]=other.read(key(dx,n,'Mesh'))
        with zipfile.ZipFile(out,'w') as dst:
            for i in old.infolist():dst.writestr(copy.copy(i),updates[i.filename] if i.filename in updates else old.read(i))
    with zipfile.ZipFile(out) as z:assert not z.testzip()
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
