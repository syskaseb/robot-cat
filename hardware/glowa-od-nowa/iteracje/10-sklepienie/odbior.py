"""Check the selected reopened and printable meshes, isolated critical interfaces and registrations."""
from pathlib import Path
import sys,json,hashlib,zipfile
from xml.etree import ElementTree as ET
import numpy as np
from scipy.spatial import cKDTree
from mesh_core import readmesh
from stock_fit import collision
from head_parts import transform,eye_coordinate,local_field
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from sciana import sample
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(oldfile,native,base,new,trial,out):
    parts=('Maska','Potylica')
    with zipfile.ZipFile(oldfile) as a,zipfile.ZipFile(native) as b:
        assert not b.testzip()
        dx=ET.fromstring(a.read('Document.xml')); newxml=ET.fromstring(b.read('Document.xml'))
        wanted={dx.find(f".//ObjectData/Object[@name='{n}']/Properties/Property[@name='Mesh']/Mesh").get('file') for n in parts}
        added=set(b.namelist())-set(a.namelist());assert added=={'I10_'+n+'_kolor' for n in parts}
        changed={n for n in a.namelist() if a.getinfo(n).CRC!=b.getinfo(n).CRC}
        assert changed==wanted|{'GuiDocument.xml','Document.xml'}
        for n in parts:
            props=newxml.find(f".//ObjectData/Object[@name='{n}']/Properties")
            props.remove(props.find("Property[@name='Wykonczenie']"));props.set('Count',str(int(props.get('Count'))-1))
        assert ET.tostring(dx).split()==ET.tostring(newxml).split()
    rows={'I9_SHA256':digest(oldfile),'I10_SHA256':digest(native),'wymienione_wpisy':sorted(changed|added)}
    unchanged=[];clean={};walls={}
    for path in base.glob('*.npz'):
        n=path.stem;old=np.load(path);now=np.load(new/path.name)
        if n not in parts:
            assert all(np.array_equal(old[k],now[k]) for k in ('v','f'));unchanged.append(n);continue
        v,f=now['v'],now['f'];tree=cKDTree(v);v0=old['v'];x,y,z=v0.T
        wanted=np.load(trial/path.name)['v']
        re=float(tree.query(wanted)[0].max());assert re<.00008
        fixed=(z<200.)|(z>261.) if n=='Maska' else (z<205.)|(z>261.)|((x<-185.)&(z>205.))
        # Free tips and front of both pinnae. Added triangles do not change vertex positions.
        clean[n]={'maks_od_dawcy_mm':re,'nieruchome_wierzcholki':int(fixed.sum()),
                  'maks_od_nieruchomych_mm':float(tree.query(v0[fixed])[0].max())}
        assert clean[n]['maks_od_nieruchomych_mm']<.00008
        counts=[]
        for d in (old,now):
            s=mn.meshFromFacesVerts(d['f'],d['v']);hits=mr.findSelfCollidingTriangles(s)
            coords=[d['v'][d['f'][int(h.aFace)]].mean(0).round(3).tolist() for h in hits]
            counts.append(coords)
        clean[n]['wskazania_I9_I10']=counts
        assert len(counts[1])<=len(counts[0]),(n,len(counts[0]),len(counts[1]))
        a,b=readmesh(path),readmesh(new/path.name)
        # Comparable, outside-in wall measurements at the same Y and Z.
        samples=[];side=1 if n=='Potylica' else -1
        for zz in np.arange(208.,252.,2.5):
            for yy in np.arange(-77.,77.,3.5):
                pair=[]
                for solid in (a,b):
                    x0,x1=(-57,-199) if side==1 else (-350,-201)
                    hits=solid.ray_cast([x0,yy,zz],[x1,yy,zz])
                    if not hits:break
                    h=hits[0];norm=np.array(h.normal);p=np.array(h.position)
                    if side*norm[0]<.45:break
                    value=sample(solid,p,norm)
                    if value is None:break
                    pair.append(float(value))
                if len(pair)==2:samples.append([yy,zz,*pair])
        s=np.array(samples);walls[n]={'liczba':len(s),'min_I9_I10':s[:,2:].min(0).tolist(),
                      'kwantyle_5_50_95':np.percentile(s[:,2:],[5,50,95],axis=0).tolist(),'probki':samples}
    rows.update(niezmienione_siatki=unchanged,kontrola=clean)
    mask,rear=[readmesh(new/(n+'.npz')) for n in parts]
    rows['otwarcie_maski']={'kierunek_wsuwu_od_przodu':'X','skok_mm':16,
        'max_X_zmiany_czola_mm':-231.,'min_X_potylicy_mm':float(np.load(new/'Potylica.npz')['v'][:,0].min()),
        'min_X_zmiany_tylu_mm':-184.,'max_X_maski_mm':float(np.load(new/'Maska.npz')['v'][:,0].max())}
    rows['optyka_mm3']={}
    for eye in ('Cam','ToF'):
        B,q,_=eye_coordinate(eye);field=transform(local_field(eye),B,q)
        rows['optyka_mm3'][eye]=[collision(mask,field),collision(rear,field)]
    (out/'zgodnosc.json').write_text(json.dumps(rows,indent=1),encoding='utf8')
    (out/'scianki.json').write_text(json.dumps(walls,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
