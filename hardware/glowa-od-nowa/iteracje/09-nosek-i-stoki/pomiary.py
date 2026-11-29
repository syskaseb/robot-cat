"""Matching source projections, physical surface normals, recorded lamp directions and actual PNG pixels."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
from mesh_core import readmesh
from profil import parts,measure,reference
from sekcja import line
from stok import TO_LOCAL,CENTER
def unit(x):return x/np.linalg.norm(x)
def observations(m,view,folder,u):
    pose=unit(np.array([-.80,(-.58 if 'tof' in view else .58),.155]))
    side=unit(np.cross(-pose,[0.,0.,1.]));up=np.cross(pose,side)
    key=[unit(np.array(p)-[-190,0,175])for p in ((-540,-345,515),(-430,-600,370))]
    png=[np.asarray(Image.open(folder/(n+view+'.png')).convert('RGB')) for n in ('','boczne-')]
    observations=[]
    for v in range(442,496):
        point=np.array([-228,0,209])+((u+.5-380)*side+(370-v-.5)*up)*260/740
        options=[(h.distance,n,h)for n,s in m.items()for h in s.ray_cast(point+400*pose,point-400*pose)]
        _,n,h=min(options,key=lambda t:t[0]);normal=np.array(h.normal)
        observations.append(dict(px=[u,v],czesc=n,xyz=h.position,normalna=h.normal,
             cos_do_glownej_lampy=[float(normal@l)for l in key],jasnosc_PNG=[float(im[v,u]@[.2126,.7152,.0722])for im in png]))
    return observations
def run(pkg,base,new,out):
    i6=pkg/'iteracje/06-profil';reg=json.loads((i6/'rejestracja-I6.json').read_text());ref=reference(pkg)
    data={'Ola':{k:ref[k]for k in ('G','N','GN_deg','glebokosc42')}}
    for label,src,views in [('I8',base,pkg/'iteracje/08-gotowosc-montazu/widoki'),('I9',new,out/'widoki')]:
        ms=parts(src,base);m={n:readmesh(src/(n+'.npz'))for n in ms};v,f=ms['Maska']
        d={'rzuty':{},'przekroje':{},'normalne_w_rzucie':{}}
        for a,p in [(0,0),(17,4)]:
            s=measure(ms,a,p,np.asarray(reg[f'{a}_{p}']['kotwa']))
            d['rzuty'][f'{a}_{p}']={k:s[k] for k in ('G','N','GN_deg','glebokosc42','styczne_deg')}
        z=np.arange(166.,196.01,.5)
        for y in (-15.,-13.,-11.,-9.,-6.,0.,6.,9.,11.,13.,15.):
            xx=line(v,f,y,z);t=np.rad2deg(np.arctan2(1.,xx[2:]-xx[:-2]));levels=z[1:-1]
            active=t[(levels>=174.5)&(levels<=189.)]
            d['przekroje'][str(y)]=dict(Z=levels.tolist(),X=xx[1:-1].tolist(),kat_deg=t.tolist(),
                nadmiar_obrotu_174_5_do_189_deg=float(abs(np.diff(active)).sum()-abs(active[-1]-active[0])),
                styczne_179_187_192=[float(t[np.argmin(abs(levels-h))]) for h in (179,187,192)])
        for view,u in [('skos-tof',340),('skos-kamera',419)]:
            d['normalne_w_rzucie'][view]=observations(m,view,views,u)
        # The accepted chin and pad centre are below the actual changed bridge.
        low={};model=m['Maska']
        for h in (126.,134.,140.,144.):
            low[str(h)]=[float(model.ray_cast([-335,y,h],[-230,y,h])[0].position[0])for y in (-25,-15,-7,0,7,15,25)]
        d['dol_pyszczka_X_mm']=low
        data[label]=d
    (out/'profil-i-normalne.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
