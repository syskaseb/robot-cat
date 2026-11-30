"""Replace just the two mesh payloads in the pinned native whole robot; retain all facet finishes."""
from pathlib import Path
from xml.etree import ElementTree as ET
import tempfile,zipfile,copy,sys,hashlib
import numpy as np, FreeCAD as A,Mesh
def run(base,arr,out):
    if out.exists() or hashlib.sha256(base.read_bytes()).hexdigest()!='9c7e2776b42e8719f7801d5f452f4bfc520448ba50218f03d5283cb480f0288d':raise ValueError('Źródło lub plik docelowy.')
    def key(root,n):
        return root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='Mesh']/Mesh").get('file')
    with tempfile.TemporaryDirectory(dir=arr) as tmp,zipfile.ZipFile(base) as src:
        old=ET.fromstring(src.read('Document.xml'));doc=A.newDocument('Ksztalt')
        for n in ('Maska','Potylica'):
            a=np.load(arr/(n+'.npz'));v,f=a['v'],a['f'];o=doc.addObject('Mesh::Feature',n)
            o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in v.tolist()],[tuple(t) for t in f.tolist()]))
            assert o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds(),n
            vv,ff=o.Mesh.Topology;assert np.array_equal(np.array([tuple(p) for p in vv],dtype='f')[ff],v[f])
        d=Path(tmp)/'m.FCStd';doc.recompute();doc.saveAs(str(d));A.closeDocument(doc.Name)
        with zipfile.ZipFile(d) as donor,zipfile.ZipFile(out,'w') as dst:
            dx=ET.fromstring(donor.read('Document.xml'))
            changes={key(old,n):donor.read(key(dx,n)) for n in ('Maska','Potylica')}
            for info in src.infolist():dst.writestr(copy.copy(info),changes[info.filename] if info.filename in changes else src.read(info))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
