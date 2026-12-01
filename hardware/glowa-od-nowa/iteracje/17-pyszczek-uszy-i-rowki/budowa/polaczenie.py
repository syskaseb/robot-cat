from pathlib import Path
import numpy as np,sys,json,shutil,trimesh
from scipy.spatial import cKDTree
import zszycie as zs,odstep,muszla,grafit

def run(work,original,modified,donor,native,out):
    out.mkdir(exist_ok=True,parents=True)
    stats={}
    for n in ('Maska','Potylica'):
        v1,f1,q1=zs.piece(np.load(work/(n+'-dol.npz')),212.81,False)
        v2,f2,q2=zs.piece(np.load(work/(n+'-gora.npz')),zs.Z1,True)
        q1=zs.anchor(v1,q1,n);q2=zs.anchor(v2,q2[::-1],n)
        mid=zs.bridge(v1,q1,v2,q2)
        v,f=zs.weld(np.vstack([v1,v2]),np.vstack([f1,f2+len(v1),mid]))
        m=trimesh.Trimesh(v,f,process=False);m.remove_unreferenced_vertices()
        cs=sorted(m.split(only_watertight=False),key=lambda p:abs(p.volume),reverse=True)
        stats[n]=[(len(p.faces),round(p.volume,5),np.round(p.extents,3).tolist()) for p in cs]
        print(n,len(cs),stats[n][:4],flush=True)
        assert all(p.is_watertight for p in cs) and all(-.6<p.volume<0. for p in cs[1:])
        m=cs[0];v=m.vertices.astype('f');f=m.faces.astype('i')
        if n=='Maska':
            a=np.load(original/(n+'.npz'));b=np.load(modified/(n+'.npz'))
            assert np.array_equal(a['f'],b['f'])
            delta=b['v']-a['v'];sel=v[:,2]<205.
            d,j=cKDTree(a['v']).query(v[sel]);used=np.linalg.norm(delta[j],axis=1)>1.e-6
            print('niskie punkty, odleglosc przypisania',int(used.sum()),d[used].max(),flush=True)
            assert d[used].max()<1.e-3
            v[sel]+=delta[j]
        np.savez_compressed(out/(n+'.npz'),v=v,f=f)
    odstep.apply(out)
    grafit.shapes=muszla.surfaces;grafit.paint(native,donor,out)
    for n in ('Nos','Rygiel_nosa','Oko_Cam','Oko_ToF'):shutil.copyfile(modified/(n+'.npz'),out/(n+'.npz'))
    (out.parent/'fragmenty.json').write_text(json.dumps(stats),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
