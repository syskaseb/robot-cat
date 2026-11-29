"""Ruled frontal cheek panel, common to the lower eye and the nasal flank.

Every transverse station defines a lower pad tangent, a shoulder and a
socket tangent. Displacements in X are joined with horizontal endpoint
tangents. All section heights are in the neutral assembly frame.
"""
from pathlib import Path
import json,sys
import numpy as np,trimesh
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull
from head_parts import eye_coordinate,nose_yz
from podzial import finish

def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*t*(10+t*(-15+6*t))

# |Y|, bottom tangent Z, shoulder Z, top tangent Z, advance at shoulder.
# The medial end rises to the short nose slope, the lateral end dies out
# on the intact cheek. The shell remains a single surface throughout.
STATIONS=np.array([
    [0,158,172,185,0],[6,154,170.5,185,2.7],[14,149,167,183.5,5.1],
    [25,145,161.8,178,5.5],[39,145,159.8,173,5.7],
    [51,148,161.5,175,4.6],[63,153,165.5,181,1.65],[74,157,169,185,0]
],dtype=float)

def skin(folder,work):
    mesh=np.load(folder/'Maska.npz');v=mesh['v'].astype(float);f=mesh['f']
    from styk import surface
    v,f=surface(v,f)
    x,y,z=v.T;wide=abs(y)
    lower,ridge,upper,advance=CubicSpline(STATIONS[:,0],STATIONS[:,1:],bc_type='clamped')(np.clip(wide,0,74)).T
    lift=advance*ease(lower,ridge,z)*(1-ease(ridge,upper,z))
    # Physical clamps are the true swept oval and the nose sleeve.
    weight=np.ones(len(v))
    for name in ('Cam','ToF'):
        B,q,_=eye_coordinate(name)
        u,lat,up=((v-q)@B).T
        radius=np.hypot(lat/25.05,up/21.15)
        weight*=ease(1.04,1.26,radius)
    eq=ConvexHull(nose_yz()).equations
    dist=(v[:,1:]@eq[:,:2].T+eq[:,2]).max(axis=1)
    weight*=ease(0,18,z-(166.8-.55*wide))*ease(1.3,6.6,dist)
    # Move the front wall as a sheet. Rear structures sit past the end
    # of this smooth depth gate. The old assembly split stays planar.
    rear=-258+.0122*wide**2
    weight*=1-ease(rear+5,rear+32,x)
    # Keep more of the old inner wall as the exterior advances. An axial
    # ray starts ahead of the real panel; depth zero is its visible surface.
    # Thickness compensation therefore cannot move the selected outer rail.
    from mesh_core import clean
    source=clean(v,f)
    ids=np.flatnonzero(lift*weight>.00001)
    depth=np.zeros(len(v))
    for j in ids:
        hit=source.ray_cast([-340.,y[j],z[j]],[-180.,y[j],z[j]])
        if hit:depth[j]=max(0.,x[j]-hit[0].position[0])
    weight*=1-.62*ease(.25,4.,depth)


    v[:,0]-=lift*weight
    trimesh.Trimesh(v,f,process=False).export(work/'Maska.stl')
if __name__=='__main__':
    src,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True)
    skin(src,out)
    for eye in ('Cam','ToF'):finish(src,out,eye)
    (out/'osie.json').write_text(json.dumps({e:[v.tolist() for v in eye_coordinate(e)[:2]] for e in ('Cam','ToF')}))
