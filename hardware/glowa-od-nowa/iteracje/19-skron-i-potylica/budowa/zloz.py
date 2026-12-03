"""Write reworked solids and the rigid optical group into one self-contained FreeCAD cat."""
from pathlib import Path
import copy,sys,zipfile,tempfile,json
from xml.etree import ElementTree as ET
import FreeCAD as A,Mesh,numpy as np
def save(src,geometry,out,shift):
    if out.exists():raise FileExistsError(out)
    def prop(root,n,p):
        return root.find(f".//ObjectData/Object[@name='{n}']//Property[@name='{p}']")
    def member(root,n,p):
        return next(e.get('file') for e in prop(root,n,p).iter() if e.get('file'))
    with tempfile.TemporaryDirectory(dir=geometry) as tmp,zipfile.ZipFile(src) as old:
        root=ET.fromstring(old.read('Document.xml'));doc=A.newDocument('Skron');updates={}
        names=['Maska','Jarzmo','Potylica']+(['Oslona_Yaw'] if (geometry/'Oslona_Yaw.npz').exists() else [])
        for n in names:
            a=np.load(geometry/(n+'.npz'));v,f=a['v'],a['f'];o=doc.addObject('Mesh::Feature',n)
            t=prop(root,n,'Placement').find('PropertyPlacement')
            pos=A.Vector(*[float(t.get(k)) for k in ('Px','Py','Pz')]);rot=A.Rotation(*[float(t.get('Q'+str(k))) for k in range(4)])
            m=np.array(A.Placement(pos,rot).inverse().toMatrix().A).reshape(4,4)
            local=(v.astype(float)@m[:3,:3].T+m[:3,3]).astype('f')
            o.Mesh=Mesh.Mesh(([A.Vector(*p) for p in local.tolist()],[tuple(p) for p in f.tolist()]))
            assert o.Mesh.isSolid() and o.Mesh.countComponents()==1 and not o.Mesh.hasNonManifolds(),n
            verts,faces=o.Mesh.Topology
            assert np.array_equal(np.array([tuple(p) for p in verts],dtype='f')[faces],local[f]),n
            rgba=geometry/(n+'-rgba.npy')
            if rgba.exists():
                colors=np.load(rgba);assert colors.shape==(len(f),4) and colors.dtype==np.uint8
                updates[member(root,n,'Wykonczenie')]=len(f).to_bytes(4,'little')+colors.tobytes()
        # The placement of a native Part is present in its stored BRep too.
        stock=A.openDocument(str(src.resolve()))
        optical=[o.Name for o in stock.getObject('Optyka').Group if o.Name.startswith(('D21_CAM_primary_','D21_TOF_primary_')) or o.Name in ('D21_ToF','D21_Camera_OEM')]
        assert len(optical)==18
        for n in optical:
            src_obj=stock.getObject(n);o=doc.addObject('Part::Feature',n)
            shape=src_obj.Shape.copy();pose=shape.Placement;pose.Base=pose.Base+A.Vector(-shift,0,0);shape.Placement=pose
            o.Shape=shape
        A.closeDocument(stock.Name)
        donor=Path(tmp)/'czesci.FCStd';doc.recompute();doc.saveAs(str(donor));A.closeDocument(doc.Name)
        with zipfile.ZipFile(donor) as d:
            dx=ET.fromstring(d.read('Document.xml'))
            for n in names:updates[member(root,n,'Mesh')]=d.read(member(dx,n,'Mesh'))
            for n in optical:updates[member(root,n,'Shape')]=d.read(member(dx,n,'Shape'))
        moved=[]
        for obj in root.findall('.//ObjectData/Object'):
            n=obj.get('name')
            if n in ('D21_Camera_OEM','D21_ToF','Nos','Rygiel_nosa','Oko_ToF','Oko_Cam') or n.startswith(('D21_CAM_primary_','D21_TOF_primary_')):
                t=prop(root,n,'Placement').find('PropertyPlacement')
                t.set('Px',format(float(t.get('Px'))-shift,'.16f'));moved.append(n)
        assert len(moved)==22
        updates['Document.xml']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
        with zipfile.ZipFile(out,'w') as dst:
            for i in old.infolist():dst.writestr(copy.copy(i),updates[i.filename] if i.filename in updates else old.read(i))
    with zipfile.ZipFile(out) as z:assert z.testzip() is None
    print(moved)
if __name__=='__main__':save(*map(Path,sys.argv[1:4]),float(sys.argv[4]))
