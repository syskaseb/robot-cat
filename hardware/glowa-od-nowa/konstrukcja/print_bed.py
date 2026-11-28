"""Orient reopened native parts. The JSON records the invertible world to plate transform."""
from pathlib import Path
import numpy as np,json,sys,trimesh
from scipy.spatial.transform import Rotation
def run(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    angles={'Maska':(0,90,0),'Potylica':(0,-90,0),'Oko_Cam':(0,86,18),'Oko_ToF':(0,86,-18),'Jarzmo':(0,0,0),'Nos':(0,90,0),'Rygiel_nosa':(0,0,0),'Oslona_Yaw':(0,0,0),'Kolnierz_staly':(0,0,0)}
    rows={}
    for p in sorted(folder.glob('*.npz')):
        if p.stem not in angles:continue
        d=np.load(p);v=d['v'].astype(float);f=d['f'];n=p.stem
        if n.startswith('Oko_'):
            from head_parts import eye_coordinate
            B,_,_=eye_coordinate(n[4:])
            rot=Rotation.from_euler('y',90,degrees=True).as_matrix()@B.T
        else:rot=Rotation.from_euler('xyz',angles[n],degrees=True).as_matrix()
        vv=v@rot.T;shift=np.r_[128-(vv[:,:2].max(0)+vv[:,:2].min(0))/2,-vv[:,2].min()]
        vv+=shift
        # IEEE float32 bed coordinates can collapse coincident seam vertices.
        # Remove only triangles whose stored vertices actually coincide.
        vv32=vv.astype('f');tri=vv32[f]
        coincide=(tri[:,0]==tri[:,1]).all(1)|(tri[:,1]==tri[:,2]).all(1)|(tri[:,2]==tri[:,0]).all(1)
        f=f[~coincide];m=trimesh.Trimesh(vv32,f,process=False);file=out/(n+'.stl');m.export(file)
        a=trimesh.load_mesh(file,process=True)
        if not(a.is_watertight and a.is_winding_consistent and a.body_count==1):raise ValueError(n)
        raw=trimesh.load_mesh(file,process=False)
        dif=np.max(np.abs((raw.triangles-shift)@rot-v[f]))
        spans=a.extents
        if np.any(spans+[16,16,8]>256) or dif>.001:raise ValueError((n,spans,dif))
        rows[n]=dict(wymiary_mm=spans.tolist(),macierz_na_stol=np.c_[rot,shift].tolist(),odchylka_od_native_mm=float(dif),objetosc_cm3=float(a.volume/1000),trojkaty=len(a.faces))
    (out/'orientacje.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    print({n:np.round(a['wymiary_mm'],1).tolist() for n,a in rows.items()})
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
