"""Close the last submillimetre needle fan on its supporting sheet."""
from pathlib import Path
import numpy as np,sys,json,shutil
from pary_siatki import pairs
from geometria import ease
def run(original,after,out):
    out.mkdir(parents=True,exist_ok=True)
    data=np.load(original);x=data['v'].astype(float);f=data['f']
    v=np.load(after/'Maska.npz')['v'].astype(float)
    ref=v.copy();records=[]
    # Carry every vertex in the tiny fan rigidly, including those on its
    # almost coplanar opposite edge. Preserve the surrounding flute.
    for _ in range(5):
        h=np.array(pairs(v.astype('f'),f));print('self',len(h),flush=True)
        if not len(h):break
        from scipy.sparse.csgraph import connected_components
        from scipy.spatial.distance import cdist
        c=x[f[h]].mean((1,2));_,lab=connected_components(cdist(c,c)<2.5)
        for k in set(lab):
            ids=np.unique(f[h[lab==k]]);q=x[ids].mean(0);r=np.linalg.norm(x[ids]-q,axis=1).max()+.62
            ds=np.linalg.norm(x-q,axis=1)
            w=ease((r+1.6-ds)/1.6)
            # Restore the original triangulation exactly in the degenerate
            # fan. A translation in float32 can itself fold a 1e-5 mm facet.
            v+=w[:,None]*(x-v);records.append([*q,r])
    np.savez_compressed(out/'Maska.npz',v=v.astype('f'),f=f)
    for n in ('Maska-rgba.npy','Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz'):shutil.copyfile(after/n,out/n)
    print('max mm',np.linalg.norm(v-ref,axis=1).max(),flush=True)
    (out.parent/'wezel.json').write_text(json.dumps(records),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
