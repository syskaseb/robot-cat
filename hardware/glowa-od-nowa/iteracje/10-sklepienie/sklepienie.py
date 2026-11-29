"""Longitudinal circular guides of the upper facial and occipital shells in I9 coordinates."""
from pathlib import Path
import json, sys
import numpy as np
from model import rail, guide, fade


# (world height Z, fore/aft displacement, tangent dX/dZ) in mm.
# There is no posterior extension below the opening for the moving neck.
FOREHEAD=((207.,0.,0.),(215.,-2.7,-.06),(222.,-.85,.39),
          (233.,3.0,.22),(241.,3.6,0.),(255.,0.,0.))
def form(name,vertices):
    xyz=np.array(vertices,dtype=float,copy=True)
    x,y,z=vertices.T
    if name=='Maska':
        # C1 transition into the forehead beside the eye, ending ahead of the CSI loop.
        from head_parts import eye_coordinate
        bearing=np.ones(len(x))
        for eye in ('Cam','ToF'):
            basis,origin,_=eye_coordinate(eye)
            ax,lateral,vertical=((vertices-origin)@basis).T
            rho=np.hypot(lateral/27.3,vertical/23.4)
            bearing*=fade(1.08,1.38,rho)
        xyz[:,0]+=bearing*guide(z,FOREHEAD)*(1.-fade(39.,75.,abs(y)))*(1.-fade(-249.,-231.,x))
    return xyz

def build(base,out):
    out.mkdir(parents=True,exist_ok=True)
    rows={}
    for n in ('Maska','Potylica'):
        with np.load(base/(n+'.npz')) as old:
            v,f=old['v'],old['f']
            if n=='Potylica':
                from kopula import reshape
                from powierzchnia import rear_tris
                v,f=rear_tris(v,f)
                q=reshape(v.astype(float)).astype('f')
            else:q=form(n,v.astype(float)).astype('f')
            from powierzchnia import finish
            vp,fp=finish(q,f,n)
            np.savez_compressed(out/(n+'.npz'),v=vp,f=fp)
            active=(q!=v).any(1)
            rows[n]=dict(n=int(active.sum()),deltaX_mm=[float((q-v)[:,0].min()),float((q-v)[:,0].max())],
                         granice_zmiany=[v[active].min(0).tolist(),v[active].max(0).tolist()])
    for n,k in [('czolo',FOREHEAD),('potylica_srodek',__import__('kopula').MERIDIAN),('potylica_bok',__import__('kopula').FLANK)]:
        rows[n]={'stacje_Z_dX_pochodna':k,'luki_Z_X':rail(k)[1]}
    (out/'prowadnice.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
