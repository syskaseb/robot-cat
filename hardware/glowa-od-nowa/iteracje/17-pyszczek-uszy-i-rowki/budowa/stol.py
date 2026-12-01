"""Final bed meshes in the established printing orientations, from one reopened cat."""
from pathlib import Path
import numpy as np,trimesh,json,sys
from scipy.spatial.transform import Rotation
from osadzenie import R
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def check(v,f):
    m=trimesh.Trimesh(v,f,process=False)
    return dict(zamknieta=bool(m.is_watertight),orientacja=bool(m.is_winding_consistent),skladowe=int(m.body_count),pary=len(mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(f.astype('i'),v.astype('f')))))
def run(base,out):
    out.mkdir(exist_ok=True,parents=True);info={}
    for n,ay in [('Maska',90),('Potylica',-90),('Nos',90),('Rygiel_nosa',0)]:
        a=np.load(base/(n+'.npz'));v=a['v'].astype(float);f=a['f']
        rot=Rotation.from_euler('y',ay,degrees=True).as_matrix()
        if n in ('Nos','Rygiel_nosa'):rot=rot@R.T
        vv=v@rot.T
        shift=np.r_[128.-(vv[:,:2].max(0)+vv[:,:2].min(0))/2.,-vv[:,2].min()]
        bed=(vv+shift).astype('f')
        tri=bed[f];same=(tri[:,0]==tri[:,1]).all(1)|(tri[:,1]==tri[:,2]).all(1)|(tri[:,2]==tri[:,0]).all(1)
        emitted=f[~same];stl=out/(n+'.stl');trimesh.Trimesh(bed,emitted,process=False).export(stl)
        raw=trimesh.load_mesh(stl,process=False);clean=trimesh.load_mesh(stl,process=True)
        proof=dict(native=check(v,f),STL=check(clean.vertices,clean.faces),wymiary_mm=clean.extents.tolist(),z_rezerwa_mm=(clean.extents+[16,16,8]).tolist(),max_odchylenie_od_native_mm=float(np.abs((raw.triangles-shift)@rot-v[emitted]).max()),macierz_na_stol=np.c_[rot,shift].tolist(),trojkaty=len(emitted),zerowe_po_zapisie_na_stol=int(same.sum()))
        info[n]=proof;print(n,proof['native'],proof['STL'],np.round(clean.extents,2),flush=True)
    (out/'orientacje.json').write_text(json.dumps(info,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
