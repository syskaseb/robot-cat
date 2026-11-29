from pathlib import Path
import sys,zipfile,copy,tempfile
from xml.etree import ElementTree as ET
import FreeCAD as A,Mesh,numpy as np
def key(v,face):return tuple(sorted(tuple(x) for x in v[face].tolist()))
def payload(root,n,prop):
    node=root.find(f".//ObjectData/Object[@name='{n}']/Properties/Property[@name='{prop}']")
    return next(t.get('file') for t in node.iter() if t.get('file'))
def run(base,patch,out):
    if out.exists():raise FileExistsError(out)
    base=base.resolve();out=out.resolve()
    doc=A.openDocument(str(base));old=doc.Potylica
    p,f=old.Mesh.Topology;v=np.array([tuple(x) for x in p]);colors=np.rint(np.array(old.Wykonczenie)[:,:3]*255).astype('uint8')
    warm=(colors==[77,64,51]).all(1);f=np.array(f);ink={key(v,t) for t in f[warm]}
    dark=tuple(colors[~warm][0].astype(float)/255);brown=tuple(np.array([77,64,51])/255.)
    A.closeDocument(doc.Name)
    names=[p.stem for p in sorted(patch.glob('*.npz'))]
    with tempfile.TemporaryDirectory(dir=patch) as tmp,zipfile.ZipFile(base) as src:
        doc=A.newDocument('Naprawa')
        for n in names:
            data=np.load(patch/(n+'.npz'));v,f=data['v'],data['f']
            ids,local=np.unique(f,return_inverse=True);v=v[ids];f=local.reshape(-1,3)
            o=doc.addObject('Mesh::Feature',n);o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in v.tolist()],[tuple(x) for x in f.tolist()]))
            print(n,o.Mesh.isSolid(),o.Mesh.countComponents(),o.Mesh.hasNonManifolds(),flush=True)
            assert o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds()
            if n=='Potylica':
                u,t=o.Mesh.Topology;u=np.array([tuple(p) for p in u]);t=np.array(t)
                painted=[key(u,face) in ink for face in t]
                assert sum(painted)==len(ink)
                o.addProperty('App::PropertyColorList','Wykonczenie','Powierzchnia')
                o.Wykonczenie=[brown if p else dark for p in painted]
        donor=Path(tmp)/'z.FCStd';doc.recompute();doc.saveAs(str(donor));A.closeDocument(doc.Name)
        with zipfile.ZipFile(donor) as z,zipfile.ZipFile(out,'w') as dest:
            a,b=[ET.fromstring(t.read('Document.xml')) for t in (src,z)]
            changes={payload(a,n,k):z.read(payload(b,n,k)) for n in names for k in (['Mesh','Wykonczenie'] if n=='Potylica' else ['Mesh'])}
            for info in src.infolist():dest.writestr(copy.copy(info),changes[info.filename] if info.filename in changes else src.read(info))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
