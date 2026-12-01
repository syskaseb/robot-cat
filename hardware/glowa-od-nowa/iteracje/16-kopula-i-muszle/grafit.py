from pathlib import Path
import numpy as np,sys
from scipy.spatial import cKDTree
from loft import distances,shapes,mesh,low
import zipfile
def paint(native,base,src):
    parts={n:np.load(src/(n+'.npz')) for n in ('Maska','Potylica')}
    bodies=[mesh(a['v'],a['f']) for a in parts.values()]
    with zipfile.ZipFile(native) as archive:
        for n,a in parts.items():
            c=a['v'][a['f']].mean(1);x,y,z=c.T;ay=abs(y)
            rgba=np.tile(np.array([255,53,52,51],dtype=np.uint8),(len(c),1))
            source=np.load(base/(n+'.npz'));old=low(source['v'])[source['f']].mean(1)
            paint=np.frombuffer(archive.read('I10_'+n+'_kolor')[4:],dtype='u1').reshape(-1,4)
            lower=z<212.81;rgba[lower]=paint[cKDTree(old).query(c[lower])[1]]
            ids=np.flatnonzero((ay>20)&(z>216))
            od,ed=distances(ay[ids],z[ids]);_,dome,ear,dish=shapes(x[ids],ay[ids],z[ids],od,ed)
            ids=ids[(ear>dome+1.)&(dish>1.10)]
            for i in ids:
                h=[r.position[0] for m in bodies for r in m.ray_cast([-315.,y[i],z[i]],[-105.,y[i],z[i]])]
                if h and abs(x[i]-min(h))<.035:rgba[i]=[255,43,44,46]
            np.save(src/(n+'-rgba.npy'),rgba)
if __name__=='__main__':paint(*map(Path,sys.argv[1:4]))
