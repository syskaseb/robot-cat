"""Verify native identity, export and the load-carrying portions of the original shell."""
from pathlib import Path
import zipfile,json,sys,hashlib,numpy as np,trimesh
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from mesh_core import readmesh,box
from oslona import ray
from cable import sample,band
from head_parts import transform
from neck_fit import joint
def meshstat(v,f):
 m=trimesh.Trimesh(v,f,process=True)
 pairs=mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(m.faces.astype('i'),m.vertices.astype('f')))
 return dict(trojkaty=len(m.faces),skomponentowane=m.body_count,zamknieta=bool(m.is_watertight),orientacja=bool(m.is_winding_consistent),pary_przeciec=len(pairs))
def run(i7,base,new,scene,out):
 m8=out/'Glowa-Oli-I8.FCStd';m7=i7/'Glowa-Oli-I7.FCStd'
 with zipfile.ZipFile(m7)as a,zipfile.ZipFile(m8)as b:
  assert a.namelist()==b.namelist() and b.testzip() is None
  diff=[n for n in b.namelist() if a.read(n)!=b.read(n)]
  assert len(diff)==1 and diff[0].endswith('.bms')
 same=[]
 for f in base.glob('*.npz'):
  if f.stem=='Oslona_Yaw':continue
  a=np.load(f);b=np.load(new/f.name);assert all(np.array_equal(a[k],b[k]) for k in ['v','f']);same.append(f.stem)
 so=readmesh(base/'Oslona_Yaw.npz');sn=readmesh(new/'Oslona_Yaw.npz')
 add=sn-so;removed=so-sn
 actual=trimesh.load_mesh(out/'STL/Oslona_Yaw.stl',process=True)
 stats=meshstat(actual.vertices,actual.faces);print(stats,flush=True)
 stat={}
 for tag,p in [('I7',base),('I8',new)]:
  q=np.load(p/'Oslona_Yaw.npz');stat[tag]=meshstat(q['v'],q['f'])
 # Existing structural rails: cross-sections at the pitch support and unchanged mounting interface.
 rails=box([-180.,-67.,133.],[-97.,66.,146.])
 roof=box([-185.,-90.,181.],[-36.,90.,205.])
 inner=readmesh(scene/'D19D_YawSaddle.npz')
 mount=dict(szyny_mm3_I7=(so^rails).volume(),szyny_usuniete_mm3=(removed^rails).volume(),szyny_dodane_mm3=(add^rails).volume(),dach_usuniete_mm3=(removed^roof).volume(),dach_dodane_mm3=(add^roof).volume(),styk_z_siodlem_I7_I8_mm3=[(m^inner).volume()for m in (so,sn)])
 sec={str(z):{str(a):ray(sn,a,z)for a in (12,24,36)} for z in [148.5,151.,154.,158.,160.,163.,165.5,168.2]}
 from head_parts import eye_coordinate,local_field
 fields={}
 for n in ('Cam','ToF'):
  B,T,_=eye_coordinate(n);u=transform(local_field(n),B,T)
  fields[n]={'wspolna_objetosc_mm3':(u^sn).volume(),'odstep_co_najmniej_mm':sn.min_gap(u,80.)}
 report=dict(sha256=hashlib.sha256(m8.read_bytes()).hexdigest(),roznica_arch_num=len(diff),roznica_arch=diff,niezmienione_wydruki=same,ponowny_odczyt=stat,STL=stats,mocowanie=mount,sekcje_promieniowe_mm=sec,pola_optyki=fields,objetosc_dodana_usunieta_mm3=[add.volume(),removed.volume()])
 q=json.loads((new/'odczyt.json').read_text());q['pliki_dokumentow']=[m8.name]
 (out/'odczyt.json').write_text(json.dumps(q,indent=1))
 (out/'model.json').write_text(json.dumps(report,indent=1,default=lambda a:a.item()))
 print(mount,fields,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
