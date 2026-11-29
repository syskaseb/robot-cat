"""Bound distance during a neutral, straight 90 mm withdrawal of the sleeve."""
from pathlib import Path
import sys,json
from zakres import boundary
from mesh_core import readmesh
from meshlib import mrmeshpy as mr
def bound(a,b):
 intervals=[(45.,45.)];low=[];hits=[]
 while intervals:
  x,h=intervals.pop()
  xf=mr.AffineXf3f.translation(mr.Vector3f(0.,0.,x))
  d=mr.findDistance(a,b,xf,900.).distSq**.5;hits.append((d,x))
  l=d-h-.0002
  if l>.65 or h<.015:low.append(l)
  else:intervals.extend([(x-h/2,h/2),(x+h/2,h/2)])
 return dict(dolne_oszacowanie_mm=min(low),najmniejsza_probka_mm_i_wsuw=min(hits),odczyty=len(hits))
if __name__=='__main__':
 new,scene,out=map(Path,sys.argv[1:4]);s=boundary(readmesh(new/'Oslona_Yaw.npz'))
 d={n:bound(boundary(readmesh(scene/(n+'.npz'))),s) for n in ('D20_F0_Open_Adapter','F0_FHAC0002_30A')}
 out.write_text(json.dumps(d,indent=1));print(d)
