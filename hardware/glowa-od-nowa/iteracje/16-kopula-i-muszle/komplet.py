"""Verify the reopened meshes, plate exports and other seven pinned parts."""
from pathlib import Path
import numpy as np,trimesh,zipfile,hashlib,json,sys
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pairs(v,f):return len(mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))))
def verify(src,native,oldread,newread,previous,stl,out):
    base=json.loads((previous/'komplet.json').read_text(encoding='utf8'))
    with zipfile.ZipFile(src) as a,zipfile.ZipFile(native) as b:
        assert set(a.namelist())==set(b.namelist()) and b.testzip() is None
        changes=[name for name in a.namelist() if a.read(name)!=b.read(name)]
        assert set(changes)=={'MeshKernel2.bms','MeshKernel7.bms','I10_Maska_kolor','I10_Potylica_kolor'} or (len(changes) in (3,4) and set(changes)<= {'MeshKernel2.bms','MeshKernel7.bms','I10_Maska_kolor','I10_Potylica_kolor'})
    data={'FCStd_SHA256':sha(native),'roznice_w_arch_native':changes,'wydruki':{}}
    for n,old in base['wydruki'].items():
        a=np.load(oldread/(n+'.npz'));b=np.load(newread/(n+'.npz'))
        if n in ('Maska','Potylica'):
            file=stl/(n+'.stl');m=trimesh.load_mesh(file,process=True)
            count=pairs(b['v'],b['f']);other=pairs(m.vertices,m.faces)
            assert m.is_volume and m.body_count==1 and count==other==0
            info=dict(STL='STL/'+file.name,STL_SHA256=sha(file),pary_native=count,pary_STL=other,skladowe=int(m.body_count),zamknieta=m.is_watertight)
        else:
            assert all(np.array_equal(a[k],b[k]) for k in ('v','f'))
            assert sha(previous/old['STL'])==old['STL_SHA256']
            info=dict(STL=old['STL'],STL_SHA256=old['STL_SHA256'],siatka_jak_w_N=True)
        data['wydruki'][n]=info
    out.write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))
