"""Write only the two shells and the optional rigidly raised nose/keeper into the source cat."""
from pathlib import Path
import copy,sys,zipfile,tempfile,hashlib
from xml.etree import ElementTree as ET
import FreeCAD as A,Mesh
import numpy as np
def save(src,geometry,out):
    if out.exists():raise ValueError(out)
    def key(root,n,p):
        prop=root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='{p}']")
        return next(k.get('file') for k in prop.iter() if k.get('file'))
    names=['Maska','Potylica']
    if (geometry/'Nos.npz').exists():names+=['Nos','Rygiel_nosa']
    with tempfile.TemporaryDirectory(dir=geometry) as tmp,zipfile.ZipFile(src) as old:
        root=ET.fromstring(old.read('Document.xml'));doc=A.newDocument('Detale');updates={}
        for n in names:
            a=np.load(geometry/(n+'.npz'));v,f=a['v'],a['f'];o=doc.addObject('Mesh::Feature',n)
            tag=root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='Placement']/PropertyPlacement")
            if tag is None:raise ValueError(n)
            base=A.Vector(*[float(tag.get(k)) for k in ('Px','Py','Pz')])
            rot=A.Rotation(*[float(tag.get('Q'+str(k))) for k in range(4)])
            old_placement=A.Placement(base,rot)
            mtx=old_placement.inverse().toMatrix()
            basis=np.asarray(mtx.A,dtype=float).reshape(4,4)
            local=(v.astype(float)@basis[:3,:3].T+basis[:3,3]).astype('f')
            o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in local.tolist()],[tuple(t) for t in f.tolist()]))
            if not(o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds()):raise ValueError((n,o.Mesh.isSolid(),o.Mesh.countComponents(),o.Mesh.hasNonManifolds()))
            vv,ff=o.Mesh.Topology
            assert np.array_equal(np.array([tuple(p) for p in vv],dtype='f')[ff],local[f])
            color=geometry/(n+'-rgba.npy')
            if color.exists():
                name=key(root,n,'Wykonczenie');c=np.load(color)
                assert c.shape==(len(f),4) and c.dtype==np.uint8
                updates[name]=len(f).to_bytes(4,'little')+c.tobytes()
        donor=Path(tmp)/'czesci.FCStd';doc.recompute();doc.saveAs(str(donor));A.closeDocument(doc.Name)
        with zipfile.ZipFile(donor) as other:
            dx=ET.fromstring(other.read('Document.xml'))
            for n in names:updates[key(root,n,'Mesh')]=other.read(key(dx,n,'Mesh'))
        with zipfile.ZipFile(out,'w') as dst:
            for i in old.infolist():dst.writestr(copy.copy(i),updates[i.filename] if i.filename in updates else old.read(i))
    with zipfile.ZipFile(out) as z:assert not z.testzip()
if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
