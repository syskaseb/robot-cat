"""Check the packed native file, surface registration and re-export after reopening."""
import hashlib,json,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np,trimesh
from scipy.spatial import cKDTree
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from stok import TO_LOCAL

def digest(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def run(oldfile,native,base,new,world,out):
    props={}
    with zipfile.ZipFile(native) as a,zipfile.ZipFile(oldfile) as b:
        if a.testzip() or set(a.namelist())!=set(b.namelist()):raise ValueError('FCStd')
        xml=ET.fromstring(a.read('Document.xml'));gui=ET.fromstring(a.read('GuiDocument.xml'))
        for n in ('Maska','Nos'):
            props[n]=xml.find(f".//ObjectData/Object[@name='{n}']/Properties/Property[@name='Mesh']/Mesh").get('file')
        props['material_noska']=gui.find(".//ViewProvider[@name='Nos']//Property[@name='ShapeAppearance']/MaterialList").get('file')
        changes=[n for n in a.namelist() if a.read(n)!=b.read(n)]
        if set(changes)!=set(props.values()):raise ValueError(changes)
        raw=a.read(props['material_noska']);color=list(raw[9:12][::-1]);assert color==[57,48,43]
    fixed=[];target={}
    for p in base.glob('*.npz'):
        n=p.stem;a=np.load(p);b=np.load(new/p.name)
        if n not in ('Maska','Nos'):
            if not all(np.array_equal(a[k],b[k])for k in ('v','f')):raise ValueError(n)
            fixed.append(n);continue
        model=trimesh.load_mesh(world/(n+'.stl'),process=True)
        d=float(cKDTree(b['v']).query(model.vertices)[0].max())
        if d>.00008:raise ValueError((n,d))
        target[n]=d
    old=np.load(base/'Maska.npz');now=np.load(new/'Maska.npz')
    limits=[]
    for a,b in ((old,now),(now,old)):
        v=a['v'];loc=v@TO_LOCAL[:,:3].T+TO_LOCAL[:,3]
        outside=(abs(loc[:,1])>38)|(loc[:,2]<144.5)|(loc[:,2]>200)|(loc[:,0]>-230)
        surface=mn.meshFromFacesVerts(b['f'].astype('i'),b['v'].astype('f'))
        # All vertices outside the cheeks and the local bearing.
        distances=[mr.findProjection(mr.Vector3f(*p),surface).distSq**.5 for p in v[outside]]
        limits.append([len(distances),float(max(distances))])
    q=json.loads((out/'montaz.json').read_text());walls=json.loads((out/'scianka.json').read_text())
    for s in q['topologia'].values():
        assert s['zamknieta'] and s['spojna_orientacja'] and s['skladowe']==1 and s['pary_samoprzeciec']==0
    assert max(q['pary_mm3'].values())<.00002 and all(max(m)<.00001 for m in q['pola_mm3'].values())
    assert all(v['dolna_granica_mm']>0 for v in q['ciagly_wsuw'].values())
    assert all(max(q['droga_rygla'][s].values())<.00002 for s in ['wysun_16_mm_w_bok','wyjmij_tylem_92_mm'])
    assert max(json.loads((out/'moduly.json').read_text()).values())<.00002
    result=dict(sha256_I8=digest(oldfile),sha256_I9=digest(native),zmienione_wpisy=props,
                RGB_noska=color,niezmienione_siatki=sorted(fixed),rekonstrukcja_do_native_mm=target,
                maska_poza_zakresem_wierzcholki_i_max_mm=limits,
                liczba_prob_sciany=walls['liczba'])
    (out/'zgodnosc.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
