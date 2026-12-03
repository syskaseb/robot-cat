"""Export one reopened mask and verify the assembled nine-part set against J."""
from pathlib import Path
import copy
import hashlib
import json
import sys
import zipfile
import numpy as np
import trimesh
from stol import check

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def write_json(path,value):
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))

def export(prior,prior_read,native,read,desired,dest):
    old=json.loads((prior/'komplet.json').read_text('utf8'))
    base_native=prior/'Glowa-Oli-J.FCStd'
    assert sha(base_native)==old['FCStd_SHA256']
    with zipfile.ZipFile(base_native) as base, zipfile.ZipFile(native) as new:
        assert new.testzip() is None and base.namelist()==new.namelist()
        changed=[n for n in base.namelist() if base.getinfo(n).CRC!=new.getinfo(n).CRC]
        assert set(changed)<=set(['MeshKernel2.bms','I10_Maska_kolor']) and 'MeshKernel2.bms' in changed, changed
    (dest/'STL').mkdir(parents=True,exist_ok=True)
    records={}
    for name,row in old['wydruki'].items():
        a=np.load(read/(name+'.npz'));v,f=a['v'],a['f']
        if name!='Maska':
            b=np.load(prior_read/(name+'.npz'))
            assert np.array_equal(v,b['v']) and np.array_equal(f,b['f']),name
            path=(prior/row['STL']).resolve()
            assert sha(path)==row['STL_SHA256'],name
            records[name]=dict(row)
            records[name]['STL']=('../'+prior.name+'/'+row['STL'] if not row['STL'].startswith('../') else row['STL'])
            records[name]['geometria_native_J_identyczna']=True
            continue
        model=check(v,f)
        req=np.load(desired/'Maska.npz')
        err=float(np.abs(req['v'][req['f']]-v[f]).max())
        assert err<.00014
        assert model==dict(zamknieta=True,orientacja=True,skladowe=1,pary=0),model
        rot=np.array(row['macierz_do_STL'])[:,:3]
        q=v.astype(float)@rot.T
        offset=np.r_[-np.rint((q[:,:2].max(0)+q[:,:2].min(0))*.5),-q[:,2].min()]
        bed=(q+offset).astype('f')
        t=bed[f]
        same=(t[:,0]==t[:,1]).all(1)|(t[:,1]==t[:,2]).all(1)|(t[:,2]==t[:,0]).all(1)
        faces=f[~same]
        path=dest/'STL/Maska.stl'
        trimesh.Trimesh(bed,faces,process=False).export(path)
        exact=trimesh.load_mesh(path,process=False)
        error=float(np.abs((exact.triangles-offset)@rot-v[faces]).max())
        saved=trimesh.load_mesh(path,process=True)
        proof=check(saved.vertices,saved.faces)
        assert proof==model and error<.00015,(proof,error)
        ext=saved.extents
        records[name]=dict(STL='STL/Maska.stl',STL_SHA256=sha(path),native=model,wydruk=proof,
                           macierz_do_STL=np.c_[rot,offset].tolist(),umiesc_srodek_XY_stolu_mm=[128,128],
                           zerowe_na_stole=int(sum(same)),odchylenie_po_zapisie_mm=err,odchylenie_native_STL_mm=error,
                           wymiary_mm=ext.tolist(),z_rezerwa_mm=(ext+[16,16,8]).tolist())
    assert len(records)==9 and max(max(row['z_rezerwa_mm']) for row in records.values())<256.
    write_json(dest/'komplet.json',dict(J_SHA256=old['FCStd_SHA256'],FCStd_SHA256=sha(native),
               aktualizowane_pola_native=changed,wydruki=records))
    print(records['Maska'],flush=True)

if __name__=='__main__':export(*map(Path,sys.argv[1:7]))
