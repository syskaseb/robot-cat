"""Register the I2 ear-root landmarks and the four eye-registered colour samples in both CADs."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from mesh_core import readmesh
from profil import S
from nowe_uszy import tables
from head_profiles import wz
def run(pkg,base,new,out):
    a,p=np.radians([17.,4.]);side=[-np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)]
    roots=json.loads((pkg/'iteracje/02-uszy/porownanie.json').read_text(encoding='utf8'))['I2']
    shapes=[{n:readmesh(folder/(n+'.npz')) for n in ('Maska','Potylica')} for folder in (base,new)]
    points=[]
    for key,row in roots['nasady'].items():
        front=key.startswith('front');direction=np.array([-1.,0,0] if front else side)
        right=np.cross([0,0,1.],direction);right/=np.linalg.norm(right);up=np.cross(direction,right)
        shift=218*260/740/21 if front else S;centre=np.array([0.,0,189.675] if front else [-255.85,-40,190])
        origin=np.array([30.,39.] if front else [24.,41.])-np.array([0.,0.] if front else [4.125,.125])/shift
        for u,v in row['koniec_przedni_i_tylny_lub_lewy_i_prawy']:
            pole=centre+((u-origin[0])*right-(v-origin[1])*up)*shift
            hits=[]
            for ms in shapes:
                result=[(h.distance,n,h.position) for n,m in ms.items() for h in m.ray_cast(pole+450*direction,pole-450*direction)]
                hits.append(min(result) if result else None)
            delta=float(np.linalg.norm(np.subtract(hits[0][2],hits[1][2]))) if all(hits) else None
            points.append(dict(widok=key,piksel=[u,v],I9=hits[0],I10=hits[1],roznica_wzdluz_promienia_mm=delta))
    # Detect changes in the actual vertices closest to the I2 terminal landmarks.
    v=np.load(base/'Potylica.npz')['v'];tree=cKDTree(np.load(new/'Potylica.npz')['v'])
    apex={}
    for key,val in roots['czubki'].items():
        pt=v[np.linalg.norm(v-val['swiat'],axis=1).argmin()]
        apex[key]={'XYZ':pt.tolist(),'delta_mm':float(tree.query(pt)[0])}
    registration=json.loads((out/'kotwy-I9.json').read_text())
    params=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
    source=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    samples=[]
    for kind,box in [('front',(10,15,15,20)),('front',(46,14,50,19)),('bok',(41,19,44,24))]:
        cadname='front' if kind=='front' else 'bok-planszy'
        sample={'rzut':kind,'pole':box}
        for label,path in [('Ola',None),('I9',pkg/'iteracje/09-nosek-i-stoki/widoki'),('I10',out/'widoki')]:
            if path is None:im=source.crop(params[kind]['kadr_xyxy']).crop(box)
            else:
                anchor=json.loads((path/'scena.json').read_text())['kotwy_w_obrazie'][cadname]
                uv=([30,39] if kind=='front' else registration['17_4']['kotwa'])
                scale=218/21 if kind=='front' else S*740/260
                rect=np.tile(anchor,2)+(np.array(box)-np.tile(uv,2))*scale
                im=Image.open(path/(cadname+'.png')).crop(tuple(rect.round().astype(int)))
            sample[label]=np.median(np.asarray(im).reshape(-1,3),axis=0).round(1).tolist()
        samples.append(sample)
    guide=[]
    for h in (253.,271.,290.,307.):
        outer,inner=[np.interp(h,t[:,1],t[:,0]) for t in tables()[:2]]
        phase=(h-218.)/(wz(7.5)-218.)
        ru=.734*np.sqrt(max(0.,1.-((phase-.58)/.326)**2))
        cy=(inner+outer)/2.;ry=(outer-inner)/2.
        guide.append([h,float(cy+ry*(-.02-ru)),float(cy+ry*(-.02+ru))])
    (out/'uszy.json').write_text(json.dumps(dict(czubki=apex,przebieg_nasad=points,mediany_RGB=samples,granica_Z_absY_min_max_mm=guide),indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
