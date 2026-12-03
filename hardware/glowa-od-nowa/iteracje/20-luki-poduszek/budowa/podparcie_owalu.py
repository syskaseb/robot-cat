"""Lateral return of the cavity side of the cheeks, in assembled mm.
An explicit increasing coordinate through the wall holds the exterior datum.
The deeper end returns to zero above the true 16-mm key travel."""
from pathlib import Path
import numpy as np,json
from luki import ease
from mesh_core import clean
from podzial import intersections
def run(folder):
    path=folder/'Maska.npz';a=np.load(path);v=a['v'].astype(float);f=a['f']
    m=clean(v,f);q=v.copy();x,y,z=v.T;s=np.abs(y)
    envelope=ease((x+302.)/12)*ease((-239-x)/14)*ease((z-127)/11)*ease((167-z)/10)*ease((s-25.7)/10)
    ids=np.flatnonzero(envelope>0);change=[];separations=[]
    for i in ids:
        sign=np.sign(y[i])
        hits=m.ray_cast([x[i]+.00018,sign*106,z[i]+.00031],[x[i]+.00018,0,z[i]+.00031])
        if not hits:continue
        d=sign*hits[0].position[1]-s[i]
        # The exposed first 0.3 mm is untouched. As depth increases the
        # whole remaining wall grows to the cavity, rather than translating
        # selected triangle fans in isolation. dY'/dY >= 1-1.35*1.875/10.
        if d<=.30:continue
        w=1.35*envelope[i]*ease((d-.30)/.65)
        q[i,1]-=sign*w;change.append(w);separations.append(d)
    h=intersections(q,f)
    if len(h):raise ValueError(('przeciecia',len(h),h[:7]))
    np.savez_compressed(path,v=q.astype('f'),f=f)
    result=dict(punkty_w_glab_scianki=len(change),maks_przyrost_do_wewnatrz_Y_mm=max(change),
                min_odleglosc_wezla_od_zewnetrznej_powierzchni_w_Y_mm=min(separations),pas_zewnetrzny_bez_zmian_mm=.30)
    (folder.parent/'podparcie.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
