"""Only the two new bed meshes; the other seven are linked after native triangle checks."""
from pathlib import Path
import numpy as np,trimesh,sys,json,hashlib,zipfile,os
from stol import check
from xml.etree import ElementTree as ET

def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def validate(donor,oldread,native,read,desired,folder):
    folder.mkdir(exist_ok=True,parents=True);out=folder/'STL';out.mkdir(exist_ok=True)
    records={};prior=json.loads((donor.parent/'komplet.json').read_text('utf8'))['wydruki']
    table=json.loads((donor.parent/'STL/orientacje.json').read_text('utf8'))
    with zipfile.ZipFile(donor) as a,zipfile.ZipFile(native) as b:
        assert set(a.namelist())==set(b.namelist()) and b.testzip() is None
        different=[k for k in a.namelist() if a.read(k)!=b.read(k)]
        root=ET.fromstring(a.read('Document.xml'))
        allowed=set()
        for name,prop in [('Maska','Mesh'),('Maska','Wykonczenie'),('Nos','Mesh')]:
            obj=root.find(f".//ObjectData/Object[@name='{name}']//Property[@name='{prop}']")
            allowed.update(k.get('file') for k in obj.iter() if k.get('file'))
        assert set(different)==allowed,different
    for name,item in prior.items():
        a=np.load(read/(name+'.npz'));v,f=a['v'],a['f']
        if name not in ('Maska','Nos'):
            old=np.load(oldread/(name+'.npz'))
            assert np.array_equal(old['v'],v) and np.array_equal(old['f'],f)
            target=(donor.parent/item['STL']).resolve();assert sha(target)==item['STL_SHA256']
            rec=dict(STL='../'+donor.parent.name+'/'+item['STL'] if not item['STL'].startswith('../') else item['STL'],STL_SHA256=item['STL_SHA256'],jak_U3=True)
        else:
            rot=np.array(table[name]['macierz_na_stol'])[:,:3]
            coords=v.astype(float)@rot.T
            shift=np.r_[128.-(coords[:,:2].max(0)+coords[:,:2].min(0))*.5,-coords[:,2].min()]
            bed=(coords+shift).astype('f')
            tri=bed[f];same=(tri[:,0]==tri[:,1]).all(1)|(tri[:,1]==tri[:,2]).all(1)|(tri[:,2]==tri[:,0]).all(1)
            emitted=f[~same];path=out/(name+'.stl');trimesh.Trimesh(bed,emitted,process=False).export(path)
            clean=trimesh.load_mesh(path,process=True);raw=trimesh.load_mesh(path,process=False)
            req=np.load(desired/(name+'.npz'))
            delta=float(np.abs(req['v'][req['f']]-v[f]).max())
            rec=dict(STL='STL/'+name+'.stl',STL_SHA256=sha(path),native=check(v,f),wydruk=check(clean.vertices,clean.faces),trojkaty=len(emitted),
                     blad_po_otwarciu_mm=delta,blad_native_STL_mm=float(np.abs((raw.triangles-shift)@rot-v[emitted]).max()),
                     wymiary_mm=clean.extents.tolist(),z_rezerwa_mm=(clean.extents+[16,16,8]).tolist(),macierz_na_stol=np.c_[rot,shift].tolist())
            assert delta<.00012 and max(rec['z_rezerwa_mm'])<256
            assert all(p['pary']==0 and p['skladowe']==1 and p['orientacja'] and p['zamknieta'] for p in (rec['native'],rec['wydruk'])),rec
        records[name]=rec;print(name,rec.get('native','jak U3'),flush=True)
    (folder/'komplet.json').write_text(json.dumps(dict(FCStd_SHA256=sha(native),U3_SHA256=sha(donor),rozne_wpisy_ZIP=different,wydruki=records),indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':validate(*map(Path,sys.argv[1:7]))
