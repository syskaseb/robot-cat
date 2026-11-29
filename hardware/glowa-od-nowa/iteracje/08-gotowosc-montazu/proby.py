"""Compare the four real 2.10 mm jackets in the nine recorded poses with the I7 and reopened I8 assembly."""
import numpy as np,json,sys
from pathlib import Path
from petla import paths,length,source
from tof_route import tube
from mesh_core import readmesh,M
from neck_fit import joint
from head_parts import transform
from inspect_scene import classify
from scipy.spatial import cKDTree
from cable import sample,band
def lane_gap(q):
 pts=[]
 for p in q:
  ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,ss[-1],int(ss[-1]/.2)+1)
  pts.append(np.stack([np.interp(u,ss,p[:,k])for k in range(3)],axis=1))
 return min(cKDTree(p).query(t)[0].min() for i,p in enumerate(pts) for t in pts[i+1:])-2.1
def run(pkg,base,new,scene,out):
 old=readmesh(base/'Oslona_Yaw.npz');s=readmesh(new/'Oslona_Yaw.npz');stock={};fallback=[]
 for f in scene.glob('*.npz'):
  with np.load(f) as d:v=d['v'];lo=v.min(0);hi=v.max(0)
  if np.any(lo>[18,54,184]) or np.any(hi<[-175,-55,132]):continue
  try:stock[f.stem]=readmesh(f)
  except ValueError:stock[f.stem]=M.hull_points(v);fallback.append(f.stem)
 results=[];gaps=[];counts={}
 for p in source(pkg)['motion']:
  yaw,pitch=p['yaw'],p['pitch'];R,t=joint(yaw,0)
  init=[np.asarray(q)for q in p['cores']];trial=paths(yaw,pitch,0.)
  h=max(np.max(np.abs(a-b))for a,b in zip(init,paths(yaw,pitch,17)))
  if h>.00002:raise ValueError(('I7',yaw,pitch,h))
  gaps.append([yaw,pitch,lane_gap(init),lane_gap(trial)])
  rf=sample(yaw,pitch);ffc=band(*rf[:3]);cams=[round((ffc^transform(o,R,t)).volume(),5) for o in [old,s]]
  counts[str((yaw,pitch))]={'CSI_tuleja_mm3':cams,'wolne_CSI_mm':rf[3]['mm_wolne']}
  obstacles={}
  for n,m in stock.items():
   cl=classify(n);xf=joint(yaw,pitch if cl=='pitch' else 0)
   obstacles[n]=transform(m,*xf) if cl!='fixed' else m
  for i,(aa,bb) in enumerate(zip(init,trial)):
   left=tube(aa,1.05,24);right=tube(bb,1.05,24)
   v0,v1=np.asarray(left.bounding_box()).reshape(2,3);t0,t1=np.asarray(right.bounding_box()).reshape(2,3)
   rec={};clear={};nr=['Kolnierz_staly','Oslona_Yaw','D19D_YawMatedPair','E19_BUS_population','E19_BUS_PCB']
   for n,m in obstacles.items():
    m1=transform(s,R,t) if n=='Oslona_Yaw' else m
    if n in nr:clear[n]=round(right.min_gap(m1,20.),3)
    lo,hi=np.asarray(m.bounding_box()).reshape(2,3)
    if np.any(hi<np.minimum(v0,t0)) or np.any(lo>np.maximum(v1,t1)):continue
    val=[(left^m).volume(),(right^m1).volume()]
    if max(val)>.005:rec[n]=np.round(val,4).tolist()
   results.append(dict(yaw=yaw,pitch=pitch,EXT=11+i,dlugosc_mm=length(bb),blad_koncow_mm=float(np.max(np.abs(aa[[0,-1]]-bb[[0,-1]]))),przeciecia_I7_I8_mm3=rec,odstep_I8_mm_do20=clear))
  print('pose',yaw,pitch,flush=True)
 data=dict(przewody=results,odstep_miedzy_koszulkami_I7_I8_mm=gaps,CSI=counts,obwiednia_wypukla_zamiast_niezamknietej_teselacji=fallback,czesci_w_regionie=list(stock),pomiar_fizyczny=None)
 out.write_text(json.dumps(data,indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
