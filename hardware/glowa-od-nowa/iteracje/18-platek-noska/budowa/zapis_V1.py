"""Write the two selected world-space meshes into the verified U3 whole-cat document."""
from pathlib import Path
import tempfile,zipfile,copy,sys
from xml.etree import ElementTree as ET
import FreeCAD as A,Mesh,numpy as np

def file_for(root,name,prop):
    obj=root.find(f".//ObjectData/Object[@name='{name}']")
    return next(e.get('file') for e in obj.find(f".//Property[@name='{prop}']").iter() if e.get('file'))

def save(original,geom,out):
    if out.exists():raise FileExistsError(out)
    with zipfile.ZipFile(original) as base,tempfile.TemporaryDirectory(dir=geom.parent) as tmp:
        xml=ET.fromstring(base.read('Document.xml'));doc=A.newDocument('Nosek');data={}
        try:
            for n in ('Maska','Nos'):
                a=np.load(geom/(n+'.npz'));v,f=a['v'],a['f']
                pp=xml.find(f".//ObjectData/Object[@name='{n}']//Property[@name='Placement']/PropertyPlacement")
                pose=A.Placement(A.Vector(*[float(pp.get(t)) for t in ('Px','Py','Pz')]),A.Rotation(*[float(pp.get('Q'+str(i))) for i in range(4)]))
                inv=np.array(pose.inverse().toMatrix().A).reshape(4,4)
                loc=(v.astype(float)@inv[:3,:3].T+inv[:3,3]).astype('f')
                ob=doc.addObject('Mesh::Feature',n)
                ob.Mesh=Mesh.Mesh(([A.Vector(*p) for p in loc.tolist()],[tuple(t) for t in f.tolist()]))
                if not (ob.Mesh.isSolid() and ob.Mesh.countComponents()==1 and not ob.Mesh.hasNonManifolds()):raise ValueError(n)
                if n=='Maska':
                    k=file_for(xml,n,'Wykonczenie');payload=base.read(k)
                    rows=np.frombuffer(payload[4:],dtype='uint8').reshape(-1,4)
                    assert len(rows)==int.from_bytes(payload[:4],'little') and np.all(rows==rows[0])
                    data[k]=len(f).to_bytes(4,'little')+rows[0].tobytes()*len(f)
            doc.recompute();donor=Path(tmp)/'czesci.FCStd';doc.saveAs(str(donor))
        finally:A.closeDocument(doc.Name)
        with zipfile.ZipFile(donor) as d:
            other=ET.fromstring(d.read('Document.xml'))
            for n in ('Maska','Nos'):data[file_for(xml,n,'Mesh')]=d.read(file_for(other,n,'Mesh'))
        with zipfile.ZipFile(out,'w') as dst:
            for m in base.infolist():dst.writestr(copy.copy(m),data[m.filename] if m.filename in data else base.read(m.filename))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None

if __name__=='__main__':save(*map(Path,sys.argv[1:4]))
