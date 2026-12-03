"""Export just the two reopened shells, verify all nine print sources and the archive delta."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,hashlib,zipfile,json,os
import numpy as np
import trimesh
from stol import check

def sha(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()
def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def run(prior,before,model,after,requested,dest):
    old=json.loads((prior/'komplet.json').read_text('utf8'))
    native=prior/'Glowa-Oli-P.FCStd'
    assert sha(native)==old['FCStd_SHA256']
    with zipfile.ZipFile(native) as a,zipfile.ZipFile(model) as b:
        assert b.testzip() is None and a.namelist()==b.namelist()
        xml=ET.fromstring(a.read('Document.xml'))
        changed=[n for n in a.namelist() if a.getinfo(n).CRC!=b.getinfo(n).CRC]
        expected=[]
        for name,prop in [('Maska','Mesh'),('Potylica','Mesh'),('Potylica','Wykonczenie'),('Maska','Wykonczenie')]:
            node=xml.find(f".//ObjectData/Object[@name='{name}']//Property[@name='{prop}']")
            expected.append(next(child.get('file') for child in node.iter() if child.get('file')))
        assert set(changed)==set(expected),(changed,expected)
    target=dest/'STL'
    target.mkdir(parents=True,exist_ok=True)
    records={}
    for name,row in old['wydruki'].items():
        m=np.load(after/(name+'.npz'))
        v,f=m['v'],m['f']
        if name not in ('Maska','Potylica'):
            orig=np.load(before/(name+'.npz'))
            assert np.array_equal(v,orig['v']) and np.array_equal(f,orig['f'])
            donor=(prior/row['STL']).resolve()
            assert sha(donor)==row['STL_SHA256'],name
            records[name]={'STL':os.path.relpath(donor,prior).replace('\\','/'),'STL_SHA256':sha(donor),'identyczna_siatka_P':True,'wymiary_mm':row['wymiary_mm'],'z_rezerwa_mm':row['z_rezerwa_mm']}
            if not records[name]['STL'].startswith('../'):
                records[name]['STL']='../'+prior.name+'/'+records[name]['STL']
            continue
        need=np.load(requested/(name+'.npz'))
        delta=float(np.abs(need['v'][need['f']]-v[f]).max())
        assert delta<.00014
        transform=np.asarray(row['macierz_do_STL'])
        rot=transform[:,:3]
        proj=v.astype(float)@rot.T
        offset=np.r_[-np.rint(.5*(proj[:,:2].max(0)+proj[:,:2].min(0))),-proj[:,2].min()]
        bed=(proj+offset).astype('f')
        tris=bed[f]
        flat=np.any(np.all(tris==np.roll(tris,1,axis=1),axis=2),axis=1)
        file=target/(name+'.stl')
        trimesh.Trimesh(bed,f[~flat],process=False).export(file)
        raw=trimesh.load_mesh(file,process=False)
        error=float(abs((raw.triangles-offset)@rot-v[f[~flat]]).max())
        clean=trimesh.load_mesh(file,process=True)
        proof=check(v,f)
        stl=check(clean.vertices,clean.faces)
        print(name,proof,stl,error,flush=True)
        assert proof==stl==dict(zamknieta=True,orientacja=True,skladowe=1,pary=0) and error<.00015
        records[name]=dict(STL='STL/'+file.name,STL_SHA256=sha(file),native=proof,wydruk=stl,odchylenie_po_zapisie_mm=delta,odchylenie_native_STL_mm=error,zerowe_na_stole=int(sum(flat)),macierz_do_STL=np.c_[rot,offset].tolist(),umiesc_srodek_XY_stolu_mm=[128,128],wymiary_mm=clean.extents.tolist(),z_rezerwa_mm=(clean.extents+[16,16,8]).tolist())
    assert len(records)==9 and max(max(r['z_rezerwa_mm']) for r in records.values())<256.
    save(dest/'komplet.json',dict(P_SHA256=sha(native),FCStd_SHA256=sha(model),aktualizowane_pola_native=changed,wydruki=records))
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
