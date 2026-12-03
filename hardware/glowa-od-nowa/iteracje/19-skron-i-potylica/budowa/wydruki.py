"""Write changed bed meshes from one reopened whole-cat document. Compare the
remaining rigid part geometry and its previously issued, hash-pinned STL."""
from pathlib import Path
import numpy as np,trimesh,sys,json,hashlib,os
from stol import check
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def run(source,oldro,native,rd,desired,dest):
    stl=dest/'STL';stl.mkdir(parents=True,exist_ok=True)
    records={};prior=json.loads((source.parent/'komplet.json').read_text('utf8'))['wydruki']
    table={}
    for folder in ['11-poranny-komplet','17-pyszczek-uszy-i-rowki']:
        table.update(json.loads((source.parent.parent/folder/'STL/orientacje.json').read_text('utf8')))
    for name,p in prior.items():
        a=np.load(rd/(name+'.npz'));v,f=a['v'],a['f'];info=check(v,f)
        if name in ['Potylica','Jarzmo','Maska','Oslona_Yaw']:
            assert info==dict(zamknieta=True,orientacja=True,skladowe=1,pary=0),(name,info)
            req=np.load(desired/(name+'.npz'));err=float(np.max(np.abs(req['v'][req['f']]-v[f])))
            assert err<.00014,(name,err)
            rot=np.array(table[name]['macierz_na_stol'])[:,:3]
            q=v.astype(float)@rot.T
            offset=np.r_[-np.rint((q[:,:2].max(0)+q[:,:2].min(0))*.5),-q[:,2].min()]
            bed=(q+offset).astype('f')
            t=bed[f];same=(t[:,0]==t[:,1]).all(1)|(t[:,1]==t[:,2]).all(1)|(t[:,2]==t[:,0]).all(1)
            emitted=f[~same]
            path=stl/(name+'.stl');trimesh.Trimesh(bed,emitted,process=False).export(path)
            raw=trimesh.load_mesh(path,process=False)
            diff=float(np.max(np.abs((raw.triangles-offset)@rot-v[emitted])))
            assert diff<.00015
            rec=dict(STL='STL/'+path.name,odchylenie_po_zapisie_mm=err,odchylenie_native_STL_mm=diff,
                     macierz_do_STL=np.c_[rot,offset].tolist(),umiesc_srodek_XY_stolu_mm=[128,128],zerowe_na_stole=int(sum(same)))
        else:
            data=np.load(oldro/(name+'.npz'));dx=-11.5 if name in ('Nos','Rygiel_nosa','Oko_ToF','Oko_Cam') else 0
            delta=np.max(np.abs((v-np.array([dx,0,0]))-data['v']))
            assert np.array_equal(f,data['f']) and delta<.0001,(name,delta)
            path=(source.parent/p['STL']).resolve();assert sha(path)==p['STL_SHA256']
            rel='../'+source.parent.name+'/'+p['STL'] if not p['STL'].startswith('../') else p['STL']
            rec=dict(STL=rel,przesuniecie_X_mm=dx,odchylenie_po_odjeciu_przesuniecia_mm=float(delta))
        m=trimesh.load_mesh(path,process=True);bedinfo=check(m.vertices,m.faces)
        if name in ['Potylica','Jarzmo','Maska','Oslona_Yaw']:
            assert bedinfo==info,(name,bedinfo)
        assert bedinfo['zamknieta'] and bedinfo['skladowe']==1 and bedinfo['orientacja']
        allowance=(m.extents+[16,16,8]).tolist();assert max(allowance)<256
        records[name]=dict(**rec,native=info,wydruk=bedinfo,STL_SHA256=sha(path),wymiary_mm=m.extents.tolist(),z_rezerwa_mm=allowance)
        print(name,info,bedinfo,flush=True)
    (dest/'komplet.json').write_text(json.dumps(dict(V1b_SHA256=sha(source),FCStd_SHA256=sha(native),wydruki=records),indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
