"""Front shell offered to the populated yoke along its two parallel mounting holes."""
from pathlib import Path
import numpy as np,sys,json
from mesh_core import M,readmesh
from stock_fit import collision
from montaz import translation

def load_fixed(parts,oem):
    fixed={'Jarzmo':readmesh(parts/'Jarzmo.npz')}
    for file in sorted(oem.glob('*.npz')):
        if file.stem=='D21_Camera_OEM':
            a=np.load(file);solids=[M.hull_points(np.unique(v,axis=0)) for v in np.split(a['v'],np.cumsum(a['counts'])[:-1])]
            import manifold3d as mf
            fixed[file.stem]=M.batch_boolean(solids,mf.OpType.Add)
        else:fixed[file.stem]=readmesh(file)
    return fixed
def run(parts,oem,out):
    fixed=load_fixed(parts,oem)
    movers={n:readmesh(parts/(n+'.npz')) for n in ('Maska','Nos','Rygiel_nosa','Oko_Cam','Oko_ToF')}
    travel=float(np.ceil(max(v.bounding_box()[3] for v in movers.values())-min(v.bounding_box()[0] for v in fixed.values())+3.))
    direction=np.array([-1.,0.,0.]);print('travel',travel,flush=True)
    records={};log={'droga_przed_maski_mm':travel,'osie_M2_YZ':[[57,187],[-57,187]],'przebieg':records}
    for key,body in movers.items():
        rec={};records[key]=rec
        for n,s in fixed.items():
            b=np.reshape(body.bounding_box(),(2,3));a=np.reshape(s.bounding_box(),(2,3))
            yz=np.maximum(np.maximum(b[0,1:]-a[1,1:],a[0,1:]-b[1,1:]),0.)
            if np.linalg.norm(yz)>.02:
                rec[n]={'luz_rzut_YZ_mm':float(np.linalg.norm(yz))};continue
            bad=[]
            for shift in np.unique(np.r_[0,.01,.1,.4,1.,np.arange(2,travel,2),travel]):
                v=collision(body.translate(shift*direction),s)
                if v>.001:bad.append([float(shift),float(v)])
            if bad:
                rec[n]={'kolizje_mm_mm3':bad,'najwieksza':max(bad,key=lambda v:v[1])};print(key,n,rec[n]['najwieksza'],flush=True)
            else:
                start=.06 if key=='Maska' and n=='Jarzmo' else 0.
                test=translation(s,body.translate(start*direction),direction,travel-start)
                rec[n]={'odsun_start_mm':start,'ciagly_ruch':test,'koniec_mm3':collision(body,s)}
                print(key,n,round(test['dolna_granica_mm'],4),flush=True)
        out.write_text(json.dumps(log,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
