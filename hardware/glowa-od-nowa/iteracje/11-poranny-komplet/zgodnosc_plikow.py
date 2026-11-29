from pathlib import Path
from PIL import Image
import numpy as np,json,sys,hashlib
from scipy.spatial import cKDTree
pkg,old,out,original,rebuilt,native=map(Path,sys.argv[1:7])
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=np.load(original/'Maska.npz');b=np.load(rebuilt/'Maska.npz');c=np.load(native/'Maska.npz')
assert all(np.array_equal(a[k],b[k]) for k in ('v','f'))
d=cKDTree(c['v']).query(b['v'])[0].max()
res={'ponownie_wyliczona_maska':{'wierzcholki':len(a['v']),'trojkaty':len(a['f']),'identyczna_z_dawca':True,'maks_od_wierzcholkow_FreeCAD_mm':float(d)}}
sets={}
for f in sorted((out/'STL').glob('*.stl')):
    files=list((pkg/'iteracje').glob('*/STL/'+f.name))+[pkg/'STL'/f.name]
    same=[str(g.relative_to(pkg)).replace('\\','/') for g in files if g.is_file() and g.parent.parent!=out and digest(g)==digest(f)]
    sets[f.stem]=same
res['identyczne_starsze_STL_w_repo']=sets
res['czolo_na_kadrze']={}
for n in ('front','boczne-front'):
    images=[np.asarray(Image.open(path/'widoki'/(n+'.png')).convert('RGB'),int) for path in [old,out]]
    (x0,y0,x1,y1)=(278,312,482,386)
    delta=np.abs(images[0][y0:y1,x0:x1]-images[1][y0:y1,x0:x1])
    res['czolo_na_kadrze'][n]=dict(kadr_xyxy=[x0,y0,x1,y1],maks_roznica_kanalu=int(delta.max()),srednia=float(delta.mean()))
(out/'zgodnosc-plikow.json').write_text(json.dumps(res,indent=1,ensure_ascii=False),encoding='utf8')
print(d,sets,res['czolo_na_kadrze'])
