"""Geometric measurements in the re-opened native frame and existing nose prints."""
from pathlib import Path
import hashlib,json,sys
import numpy as np,trimesh
from scipy.spatial import cKDTree
from pysk import rigid
def run(pkg,old,new,out):
    sys.path.insert(0,str(pkg/'iteracje/05-potylica-zakladka'))
    from przekroj import section,mesh,HEIGHTS
    sys.path.insert(0,str(pkg/'iteracje/03-poduszki-broda'))
    from pomiar_cienia import compare
    checks={'przekroje':[],'istniejace_wydruki':{}}
    for z in [*HEIGHTS,160.,175.,190.,216.,225.,231.,237.]:
        row={'z_mm':z}
        for label,folder in [('I5',old),('I6',new)]:
            seg=np.concatenate([section(mesh(folder/(n+'.npz')),z).reshape(-1,2) for n in ('Maska','Potylica')])
            row[label]={'szerokosc_mm':float(np.ptp(seg[:,1])),'przod_x_mm':float(seg[:,0].min()),'tyl_x_mm':float(seg[:,0].max())}
        checks['przekroje'].append(row)
    orients=json.loads((pkg/'STL/orientacje.json').read_text())
    for n in ('Nos','Rygiel_nosa'):
        path=pkg/'STL'/(n+'.stl');tri=trimesh.load_mesh(path,process=False)
        mat=np.array(orients[n]['macierz_na_stol']);placed=rigid((tri.vertices-mat[:,3])@mat[:,:3])
        v=np.load(new/(n+'.npz'))['v']
        distances=[cKDTree(a).query(b)[0].max() for a,b in ((v,placed),(placed,v))]
        if max(distances)>.001:raise ValueError((n,distances))
        checks['istniejace_wydruki'][n]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'odchylka_wierzcholkow_mm':max(distances)}
    chin=compare(pkg/'iteracje/04-oczodol-poduszka/STL',out/'STL',pkg/'iteracje/05-potylica-zakladka/widoki',out/'widoki')
    for r in chin:r['I5']=r.pop('I2');r['I6']=r.pop('I3')
    checks['broda_w_skosie']=chin
    (out/'przekroje.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
