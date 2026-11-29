from pathlib import Path
import copy,sys,zipfile,tempfile,json,hashlib
from xml.etree import ElementTree as ET
import FreeCAD as App,Mesh
import numpy as np

def run(src,geometry,out,report):
    assert not out.exists()
    def props(root,n,p):return next(k.get('file') for k in root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='{p}']").iter() if k.get('file'))
    ev={};updates={}
    with tempfile.TemporaryDirectory(dir=geometry) as tmp,zipfile.ZipFile(src) as old:
        root=ET.fromstring(old.read('Document.xml'));d=App.newDocument('Barwa')
        for n in ['Maska','Potylica']:
            m=np.load(geometry/(n+'.npz'));v,f=m['v'],m['f']
            o=d.addObject('Mesh::Feature',n)
            o.Mesh=Mesh.Mesh(([App.Vector(*p) for p in v.tolist()],[tuple(t) for t in f.tolist()]))
            assert o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds(),n
            vv,ff=o.Mesh.Topology;vv=np.array([tuple(p) for p in vv],dtype='f');ff=np.array(ff)
            assert np.array_equal(vv[ff],v[f])
            rgb=np.tile(np.array([255,53,52,51],dtype='uint8'),(len(f),1));rgb[m['warm']]=[255,51,64,77]
            updates[props(root,n,'Wykonczenie')]=len(f).to_bytes(4,'little')+rgb.tobytes()
            ev[n]={'po':int(m['warm'].sum()),'trojkaty':len(f),'zaokraglenie_mm':float(m['max_error'])}
        donor=Path(tmp)/'barwa.FCStd';d.recompute();d.saveAs(str(donor));App.closeDocument(d.Name)
        with zipfile.ZipFile(donor) as other:
            dx=ET.fromstring(other.read('Document.xml'))
            for n in ev:updates[props(root,n,'Mesh')]=other.read(props(dx,n,'Mesh'))
        with zipfile.ZipFile(out,'w') as dst:
            for i in old.infolist():dst.writestr(copy.copy(i),updates[i.filename] if i.filename in updates else old.read(i))
        with zipfile.ZipFile(out) as result:
            assert result.testzip() is None and old.namelist()==result.namelist()
            assert all(result.read(n)==old.read(n) for n in result.namelist() if n not in updates)
    ev.update(FCStd_SHA256=hashlib.sha256(out.read_bytes()).hexdigest(),zmienione_wpisy=list(updates))
    report.write_text(json.dumps(ev,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
