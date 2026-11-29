"""Conservative distance bound over continuous single-axis rotations in millimetres."""
from pathlib import Path
import sys,json,numpy as np,manifold3d as mf
from zakres import boundary
from mesh_core import M,readmesh
from meshlib import mrmeshpy as mr
from neck_fit import joint,P,Y
from cable import sample,band,fixed
def certify(moving,stationary,axis,half,goal):
 a,b=boundary(stationary),boundary(moving);v=moving.to_mesh().vert_properties[:,:3]
 pivot,coord=(Y,[0,1]) if axis=='yaw' else (P,[0,2])
 radius=float(np.linalg.norm(v[:,coord]-pivot[coord],axis=1).max())
 cells=[(0.,half)];lower=[];measured=[];fail=[]
 while cells:
  center,width=cells.pop();R,t=joint(center,0) if axis=='yaw' else joint(0,center)
  xf=mr.AffineXf3f(mr.Matrix3f(*[mr.Vector3f(*r) for r in R]),mr.Vector3f(*t))
  ds=mr.findDistance(a,b,xf,900.).distSq**.5
  d=ds-2*radius*np.sin(np.radians(width)/2)-.0002;measured.append([ds,center])
  if d>=goal or width<=.015625:
   lower.append(d)
   if d<=0:fail.append([center,width,ds])
  else:cells.extend([(center-width/2,width/2),(center+width/2,width/2)])
 return dict(os=axis,zakres=[-half,half],odczyty=len(measured),najmniejszy_odczyt_mm_kat=min(measured),dolna_granica_mm=min(lower),nieudowodnione=fail)
def run(base,new,scene,out):
 def get(n):return readmesh((new if (new/(n+'.npz')).is_file() else scene)/(n+'.npz'))
 s=get('Oslona_Yaw');old=readmesh(base/'Oslona_Yaw.npz')
 data={};ff=sample(0,0)
 k=len(fixed());ribbon=band(*[a[-k:] for a in ff[:3]])
 for n,mat,axis,half,goal,reverse in [
  ('adapter_F0',get('D20_F0_Open_Adapter'),'yaw',20,4.,False),
  ('bezpiecznik_FHAC',get('F0_FHAC0002_30A'),'yaw',20,1.20,False),
  ('ReSpeaker',get('E19_ReSpeakerSource'),'yaw',20,1.,False),
  ('kolnierz_staly',get('Kolnierz_staly'),'yaw',20,.65,False),
  ('tasma_CSI_od_uchwytu_do_RPi',ribbon,'yaw',20,.65,False),
  ('potylica',get('Potylica'),'pitch',10,.09,True)]:
  data[n]=certify(mat if reverse else s,s if reverse else mat,axis,half,goal)
  print(n,data[n]['dolna_granica_mm'],len(data[n]['nieudowodnione']),flush=True)
  out.write_text(json.dumps(data,indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
