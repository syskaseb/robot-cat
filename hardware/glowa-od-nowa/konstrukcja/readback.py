import sys,json
from pathlib import Path
import numpy as np,FreeCAD as A
model,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True,parents=True)
d=A.openDocument(str(model));q={'pliki_dokumentow':[x.FileName for x in A.listDocuments().values()],'wydruki':{},'optyka':{},'szkice':{},'korpus':{}}
for obj in d.getObject('Druki').Group:
 m=obj.Mesh;v,f=m.Topology
 vv=np.array([[p.x,p.y,p.z] for p in v],dtype='f');ff=np.asarray(f,dtype='i')
 np.savez_compressed(out/(obj.Name+'.npz'),v=vv,f=ff)
 q['wydruki'][obj.Name]=dict(trojkaty=int(m.CountFacets),zamknieta=bool(m.isSolid()),skladowe=int(m.countComponents()),niemanifold=bool(m.hasNonManifolds()),objetosc=float(m.Volume),lo=vv.min(0).tolist(),hi=vv.max(0).tolist())
for obj in d.getObject('Optyka').Group:
 b=obj.Shape.BoundBox if 'Shape' in obj.PropertiesList else obj.Mesh.BoundBox
 q['optyka'][obj.Name]=[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax]
for obj in d.getObject('Szkice').Group:
 if 'Geometry' in obj.PropertiesList:q['szkice'][obj.Name]=[x.TypeId for x in obj.Geometry]
links=d.getObject('Robot').Group
q['korpus']={'elementy':len(links),'osadzone':sum(('Mesh' in o.PropertiesList and o.Mesh.CountFacets>0) or ('Shape' in o.PropertiesList and not o.Shape.isNull()) for o in links),'przyklady':[o.Name for o in links[:5]]}
(out/'odczyt.json').write_text(json.dumps(q,indent=2),encoding='utf8')
print('reopened',q['korpus'],[(n,a['zamknieta']) for n,a in q['wydruki'].items()],flush=True)
for name in list(A.listDocuments())[::-1]:A.closeDocument(name)
