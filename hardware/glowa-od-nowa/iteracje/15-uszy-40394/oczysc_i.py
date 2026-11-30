"""Keep the approved I surface. Unite only coincident vertices in the reported ear fan."""
import sys,json,numpy as np,trimesh
from pathlib import Path
def repair(src,out):
    out.mkdir(exist_ok=True,parents=True)
    notes={}
    for n in ('Maska','Potylica'):
        a=np.load(src/(n+'.npz'));v,f=a['v'],a['f']
        idx=np.arange(len(v))
        if n=='Potylica':
            x,y,z=v.T;ids=np.flatnonzero((x>-166)&(x<-148)&(y>59)&(y<62)&(z>246)&(z<266))
            _,first,inv=np.unique(v[ids],axis=0,return_index=True,return_inverse=True);idx[ids]=ids[first[inv]]
        ff=idx[f];ok=(ff!=np.roll(ff,1,axis=1)).all(1);ff=ff[ok]
        used,inv=np.unique(ff,return_inverse=True);w=v[used];ff=inv.reshape(-1,3)
        m=trimesh.Trimesh(w,ff,process=False)
        notes[n]={'pominiete_zapadniete':int((~ok).sum()),'jedna_zamknieta':bool(m.is_watertight and m.is_winding_consistent and m.body_count==1)}
        print(n,notes[n],flush=True)
        np.savez_compressed(out/(n+'.npz'),v=w,f=ff.astype('i'),parent=np.flatnonzero(ok).astype('i'))
    (out.parent/'fasety.json').write_text(json.dumps(notes,indent=1))
if __name__=='__main__':repair(*map(Path,sys.argv[1:3]))
