"""One occupied passage of the CSI ribbon, referred separately to both moving shells."""
import numpy as np,json
from pathlib import Path
from scipy.interpolate import interp1d
from mesh_core import M,readmesh,box
from luki_tasmy import solve
from neck_fit import joint
from cable import unit
from itertools import product
def section(y,p):
    pts,w,n,rec=solve(y,p,11.5,147)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    # Sample actual neutral arclength; long common tangent contains no hidden bends.
    s=np.arange(0.,187.,1.)
    def interp(arr):return np.stack([np.interp(s,lengths,k) for k in arr.T],axis=1)
    return interp(pts),unit(interp(w)),unit(interp(n)),rec
def passage(src,out):
    base=Path(src);out=Path(out);out.mkdir(exist_ok=True,parents=True)
    corners={k:[] for k in ['Potylica','Oslona_Yaw']};rows=[]
    for y,p in product(np.linspace(-20,20,9),np.linspace(-10,10,9)):
        pts,w,n,r=section(y,p);rows.append(r)
        # 1.4 mm envelope on both sides of the actual 16.8 x 1.8 ribbon
        C=np.stack([pts+u*w+v*n for u,v in product([-9.8,9.8],[-2.3,2.3])],axis=1)
        for k in corners:
            R,t=joint(y,p if k=='Potylica' else 0)
            corners[k].append((C-t)@R)
    report={}
    for k,data in corners.items():
        roi=([-172,-27,203],[-155,25,216]) if k=='Potylica' else ([-163,-30,180],[-147,22,203])
        # Every 3-mm axial slab covers the continuous ribbon corners of every pose.
        # Overlap adjacent slabs and clip to the local walls of the existing passage.
        pts=np.array(data).reshape(-1,3)
        cutters=[]
        for start in np.arange(roi[0][0],roi[1][0],2.):
            a=pts[(pts[:,0]>=start-3)&(pts[:,0]<=start+5)]
            if len(a)>3:
                cutter=M.hull_points(a)^box([start,roi[0][1],roi[0][2]],[start+2.01,roi[1][1],roi[1][2]])
                if not cutter.is_empty():cutters.append(cutter)
        import manifold3d as mf
        cutter=M.batch_boolean(cutters,mf.OpType.Add)
        original=readmesh(base/(k+'.npz'))
        removed=cutter^original
        a=removed.to_mesh()
        report[k]=dict(removed=removed.volume(),bounds=removed.bounding_box(),components=[s.volume() for s in removed.decompose()])
        cm=cutter.to_mesh();np.savez_compressed(out/(k+'-przejscie.npz'),v=cm.vert_properties[:,:3],f=cm.tri_verts)
        print(k,report[k],flush=True)
    (out/'ruch-FFC.json').write_text(json.dumps(dict(pozy=rows,ubytki=report),indent=1))
if __name__=='__main__':
    import sys
    passage(*sys.argv[1:3])
