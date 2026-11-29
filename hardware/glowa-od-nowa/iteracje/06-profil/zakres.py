"""Adaptive rigid motion clearance for the actual new volume at the back of the head."""
from pathlib import Path
import sys,json,numpy as np,manifold3d as mf
from mesh_core import readmesh,M
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from neck_fit import P,Y,joint
from stock_fit import collision
from head_parts import transform
from inspect_scene import classify
def boundary(s):
    m=s.to_mesh();return mn.meshFromFacesVerts(np.array(m.tri_verts,np.int32),np.array(m.vert_properties[:,:3],np.float32))
def sweep(s,t,dy,dp):
    a,b=boundary(t),boundary(s)
    bbox=np.array(s.bounding_box()).reshape(2,3)
    rp=np.hypot(max(abs(bbox[:,0]-P[0])),max(abs(bbox[:,2]-P[2])))
    ry=np.hypot(max(abs(bbox[:,0]-Y[0]))+.18*rp,max(abs(bbox[:,1])))
    stack=[(0.,0.,dy,dp)];ex=[];good=[];worst=[30.,0.,0.];count=0
    while stack:
        yaw,pitch,wy,wp=stack.pop()
        R,v=joint(yaw,pitch)
        xf=mr.AffineXf3f(mr.Matrix3f(*[mr.Vector3f(*r) for r in R]),mr.Vector3f(*v))
        d=mr.findDistance(a,b,xf,900.).distSq**.5;count+=1
        worst=min(worst,[d,yaw,pitch])
        margin=d-np.radians(ry*wy+rp*wp)-.0001
        if margin>0:good.append(margin);continue
        if wy<=.1 and wp<=.1:
            volume=collision(transform(s,R,v),t) if d<.0001 else 0.
            ex.append([yaw,pitch,d,volume]);continue
        if ry*wy>=rp*wp and wy>.1:
            stack.extend((yaw+i*wy/2,pitch,wy/2,wp)for i in (-1,1))
        else:stack.extend((yaw,pitch+i*wp/2,wy,wp/2)for i in (-1,1))
    return {'poz':count,'min_probka_mm_yaw_pitch':worst,'dolne_oszacowanie_mm':min(good) if good and not ex else None,'nierozstrzygniete':ex,'neutralne_mm3':collision(s,t)}
def run(base,new,scene,out):
    def get(n):return readmesh((base if (base/(n+'.npz')).exists() else scene)/(n+'.npz'))
    old=get('Potylica');q=readmesh(new/'Potylica.npz');s=q-old
    groups={'czesci_stale':['Kolnierz_staly','D20_F0_Open_Adapter','H19_FrontFrame_Print','D24_FrontLowerShroud'],'tuleja_i_oparcie':['Oslona_Yaw','D19D_YawSaddle','MG92B_Head_pitch']}
    for p in scene.glob('*.npz'):
        if p.stem.startswith(('PITCH_','Pitch688')) and classify(p.stem)=='yaw':groups['tuleja_i_oparcie'].append(p.stem)
    data={}
    for group,names in groups.items():
        t=M.batch_boolean([get(n) for n in names],mf.OpType.Add)
        data[group]=sweep(s,t,20 if group=='czesci_stale' else 0,10)
        print(group,data[group]['min_probka_mm_yaw_pitch'],len(data[group]['nierozstrzygniete']),flush=True)
    data['czesci']=groups
    out.write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
