"""Verify the released archive, its reopened parts and all nine printable meshes."""
from pathlib import Path
import hashlib,json,zipfile,sys
from xml.etree import ElementTree as ET
import numpy as np,trimesh
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from scipy.spatial import cKDTree
from mesh_core import readmesh
from head_parts import eye_coordinate,local_field,transform
from montaz import local_sections
from grubosc import run as walls
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def intersections(v,f):
    surface=mn.meshFromFacesVerts(np.asarray(f,'i'),np.asarray(v,'f'))
    pairs=mr.findSelfCollidingTriangles(surface)
    return [np.asarray(v)[f[int(h.aFace)]].mean(0).round(3).tolist() for h in pairs]
def run(i9,i10,base,old,new,out):
    native=out/'Glowa-Oli-I11.FCStd'
    with zipfile.ZipFile(i10) as a,zipfile.ZipFile(native) as b:
        if b.testzip() is not None or a.namelist()!=b.namelist():raise ValueError('Struktura zapisu')
        changes=[n for n in a.namelist() if a.getinfo(n).CRC!=b.getinfo(n).CRC]
        props=ET.fromstring(a.read('Document.xml')).find(".//ObjectData/Object[@name='Maska']/Properties")
        planned=[next(t.get('file') for t in props.find("Property[@name='%s']"%p).iter() if t.get('file')) for p in ['Mesh','Wykonczenie']]
        planned.append(ET.fromstring(a.read('Document.xml')).find(".//ObjectData/Object[@name='Kolnierz_staly']/Properties/Property[@name='Mesh']/Mesh").get('file'))
        assert sorted(planned)==sorted(changes)
    masks=[readmesh(p/'Maska.npz') for p in (base,new)]
    m=masks[1];nose=readmesh(new/'Nos.npz')
    report={'I9_SHA256':sha(i9),'I10_SHA256':sha(i10),'I11_SHA256':sha(native),'zmienione_wpisy_FCStd':changes}
    report['siatki']={}
    orient=json.loads((out/'STL/orientacje.json').read_text())
    assert len(orient)==9
    for n in orient:
        cur=np.load(new/(n+'.npz'));v,f=cur['v'],cur['f']
        before=np.load(old/(n+'.npz'))
        same=all(np.array_equal(before[k],cur[k]) for k in ('v','f'))
        assert same==(n not in ('Maska','Kolnierz_staly'))
        native_hits=intersections(v,f)
        file=out/'STL'/(n+'.stl');stl=trimesh.load_mesh(file,process=True)
        assert stl.is_watertight and stl.is_winding_consistent and stl.body_count==1
        stl_hits=intersections(stl.vertices,stl.faces)
        allowance=stl.extents+[16,16,8]
        assert np.all(allowance<256)
        report['siatki'][n]=dict(identyczna_z_I10=same,trojkaty_native=len(f),trojkaty_STL=len(stl.faces),
                                  jedna_zamknieta=True,pary_native=native_hits,pary_STL_na_stole=stl_hits,
                                  gabaryt_z_rezerwa_mm=allowance.tolist(),SHA256_STL=sha(file))
    brow=np.load(base/'Maska.npz')['v'];x,y,z=brow.T
    fixed=(z>197)&(z<258)&(x<-224)
    tree=cKDTree(np.load(new/'Maska.npz')['v'])
    dif=tree.query(brow[fixed])[0];assert dif.max()<.0001
    report['czolo_I9']={'liczba_wierzcholkow':len(dif),'maks_odleglosc_mm':float(dif.max())}
    report['styk_noska_mm']=m.min_gap(nose,5.)
    report['pary_z_maską_mm3']={n:float((m^readmesh(new/(n+'.npz'))).volume()) for n in orient if n not in ('Maska','Kolnierz_staly','Oslona_Yaw')}
    report['pola_optyki_mm3']={}
    for n in ('Cam','ToF'):
        B,q,_=eye_coordinate(n);field=transform(local_field(n),B,q)
        report['pola_optyki_mm3'][n]=float((m^field).volume())
    report['scianki_poduszek']=walls(base,new)
    section=local_sections(m,nose)
    rad=[float(v[-1]) for v in section['scianka_promieniowa_3mm_za_wlotem'].values() if v[-1] is not None]
    report['podparcie_noska_3mm_za_wlotem']={'kierunki':len(rad),'minimum_mm':min(rad)}
    (out/'odbior.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
    print('sprawdzono',len(orient),'części',report['I11_SHA256'],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
