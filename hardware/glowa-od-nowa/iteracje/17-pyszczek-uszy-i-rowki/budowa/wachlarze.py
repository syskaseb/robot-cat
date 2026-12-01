"""Contract microscopic contiguous edges only when the closed solid improves."""
from pathlib import Path
import numpy as np,trimesh,sys,shutil,json
from pary_siatki import pairs
def run(src,dst):
    dst.mkdir(parents=True,exist_ok=True)
    records={}
    for n in ('Maska','Potylica'):
        a=np.load(src/(n+'.npz'));v,f=a['v'],a['f'];colors=np.load(src/(n+'-rgba.npy'))
        log=[]
        for step in range(18):
            hit=pairs(v,f)
            if not hit:break
            pool=np.unique(f[np.asarray(hit)])
            choices=sorted((float(np.linalg.norm(v[i]-v[j])),int(i),int(j)) for k,i in enumerate(pool) for j in pool[k+1:] if np.linalg.norm(v[i]-v[j])<.025)
            for dist,i,j in choices:
                for keep_id,drop_id in ((i,j),(j,i)):
                    g=f.copy();g[g==drop_id]=keep_id;keep=(g!=np.roll(g,1,axis=1)).all(1);g=g[keep]
                    used,ix=np.unique(g,return_inverse=True);w=v[used];g=ix.reshape(-1,3)
                    m=trimesh.Trimesh(w,g,process=False)
                    if m.is_watertight and m.is_winding_consistent and m.body_count==1 and len(pairs(w,g))<len(hit):
                        log.append(dict(od=v[drop_id].tolist(),do=v[keep_id].tolist(),mm=dist,pary_przed=len(hit)));v,f,colors=w,g.astype('i'),colors[keep];break
                else:continue
                break
            else:raise ValueError((n,'nierozstrzygniete',hit))
        assert not pairs(v,f)
        np.savez_compressed(dst/(n+'.npz'),v=v,f=f);np.save(dst/(n+'-rgba.npy'),colors)
        records[n]=log
    for n in ('Nos','Rygiel_nosa','Oko_Cam','Oko_ToF'):shutil.copyfile(src/(n+'.npz'),dst/(n+'.npz'))
    (dst.parent/'wachlarze.json').write_text(json.dumps(records,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
