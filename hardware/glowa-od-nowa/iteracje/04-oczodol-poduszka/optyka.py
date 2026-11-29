"""Conservative per-solid camera hulls, complete ToF and its real mounting hardware."""
from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh,M
from stock_fit import collision
def check(native,folder,out):
    skin=readmesh(folder/'Maska.npz');r={}
    for f in sorted(native.glob('*.npz')):
        if f.stem=='D21_Camera_OEM':
            data=np.load(f)
            solids=[M.hull_points(np.unique(v,axis=0)) for v in np.split(data['v'],np.cumsum(data['counts'])[:-1])]
        else:solids=[readmesh(f)]
        r[f.stem]=round(sum(collision(skin,part) for part in solids),6)
    if 'D21_ToF' not in r or 'D21_Camera_OEM' not in r:raise ValueError('Brak modułu.')
    out.write_text(json.dumps(r,indent=2));print(r)
if __name__=='__main__':check(*map(Path,sys.argv[1:4]))
