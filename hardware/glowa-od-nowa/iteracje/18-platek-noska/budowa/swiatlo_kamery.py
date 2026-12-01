"""Angular silhouettes through the real CAD camera axis. The inclusive rectangular
bundle uses the original half angles, window and seated eye. Projections are
clipped in front of the pupil, then compared on the identical tangent plane."""
from pathlib import Path
import numpy as np,json
import manifold3d as mf
from mesh_core import readmesh
from head_parts import eye_coordinate,local_field,EYE_SPEC
from obwod import B
def evaluate(folders,out):
    eye='Cam';b,q,depth=eye_coordinate(eye);inv=np.c_[b.T,-b.T@q]
    _,_,hw,hh,ay,az=EYE_SPEC[eye];field=local_field(eye)
    window=mf.CrossSection.square([2*np.tan(np.radians(ay)),2*np.tan(np.radians(az))],center=True)
    sections=[]
    for base in folders:
        sections.append([(readmesh(base/(part+'.npz')).transform(inv)^field).trim_by_plane([-1.,0,0],-depth+.002)
                         for part in ('Maska','Nos','Potylica','Oko_Cam','Oko_ToF')])
    rows=[]
    for u,v in [(0,0),(-hw,0),(hw,0),(0,-hh),(0,hh),(-hw,-hh),(-hw,hh),(hw,-hh),(hw,hh)]:
        def project(p):
            x,y,z=p.T;t=depth-x
            # This orientation has positive determinant in the perspective coordinates.
            return np.c_[(y-u)/t,(z-v)/t,-t]
        silhouettes=[]
        for parts in sections:
            casts=[s.warp_batch(project).project() for s in parts if not s.is_empty()]
            screen=mf.CrossSection.batch_boolean(casts,mf.OpType.Add)^window
            silhouettes.append(screen)
        old,new=silhouettes;delta=new-old
        rows.append(dict(okno_YZ_mm=[u,v],U3_pole_zasloniete=old.area(),final_pole_zasloniete=new.area(),
                         nowo_zasloniete=delta.area(),odzyskane=(old-new).area(),pole_prostokata=window.area()))
    out.write_text(json.dumps(rows,indent=2),encoding='utf8')
    print(rows,flush=True)
if __name__=='__main__':
    import sys
    evaluate([Path(p) for p in sys.argv[1:3]],Path(sys.argv[3]))
