"""Affine extension across the narrow existing triangulated internal saddle lands."""
from pathlib import Path
import numpy as np,sys,json,shutil
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import connected_components
from pary_siatki import pairs
from geometria import ease
def run(original,after,out):
    out.mkdir(parents=True,exist_ok=True)
    data=np.load(original/'Maska.npz');x=data['v'].astype(float);f=data['f']
    data=np.load(after/'Maska.npz');assert np.array_equal(f,data['f']);u=data['v'].astype(float)
    ref=u.copy();report=[]
    for step in range(4):
        h=np.array(pairs(u.astype('f'),f));print('self',len(h),flush=True)
        if not len(h):break
        centers=x[f[h]].mean((1,2))
        _,labels=connected_components(cdist(centers,centers)<4.)
        for k in set(labels):
            vid=np.unique(f[h[labels==k]]);q=x[vid].mean(0)
            dd=cKDTree(x[vid]).query(x)[0]
            local=dd<3.8;phi=np.c_[x[local]-q,np.ones(local.sum())]
            weights=.4+np.exp(-.5*(dd[local]/1.8)**2)
            coeff=np.linalg.lstsq(phi*weights[:,None],(ref[local]-x[local])*weights[:,None],rcond=None)[0]
            active=dd<4.;w=ease((4.-dd[active])/3.)
            du=np.c_[x[active]-q,np.ones(active.sum())]@coeff
            u[active]+=w[:,None]*(x[active]+du-u[active])
            report.append(dict(at=q.tolist(),vertices=len(vid),affected=int(active.sum())))
    print('max deviation',np.max(np.linalg.norm(u-ref,axis=1)),flush=True)
    np.savez_compressed(out/'Maska.npz',v=u.astype('f'),f=f)
    for n in ('Maska-rgba.npy','Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz'):shutil.copyfile(after/n,out/n)
    (out.parent/'siodelko.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
