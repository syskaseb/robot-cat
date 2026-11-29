"""Read the pad shadow from two native renders and the chin outline from the released mask STL."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.signal import find_peaks
import trimesh

SCALE=.27223556437297697
OFFSET=np.array([244.38281647001497,23.90104764888096])
UPPER=np.array([[320,187.5],[324,190],[330,193],[334,194.5],[338,194.5],[342,194],[346,193],[348,192]])
LOWER=np.array([[317,192],[320,195.5],[324,198],[330,200],[337,200.8],[342,200.5],[348,199.4],[353,198.7],[358,198]])


def projected(stl):
    matrix=np.asarray(json.loads((stl/'orientacje.json').read_text(encoding='utf-8-sig'))['Maska']['macierz_na_stol'])
    m=trimesh.load_mesh(stl/'Maska.stl',process=True)
    v=(m.vertices-matrix[:,3])@matrix[:,:3]
    d=np.array([-.8,-.58,.155]);d/=np.linalg.norm(d)
    h=np.cross([0,0,1],d);h/=np.linalg.norm(h)
    up=np.cross(d,h)
    pixels=(v-[-228,0,209])@np.stack([h,-up]).T*(740/260)+[380,370]
    return (pixels*SCALE+OFFSET)[m.faces]


def bottom(tri,u):
    cuts=tri[(tri[:,:,0].min(1)<=u)&(tri[:,:,0].max(1)>u)]
    lo=np.full(len(cuts),np.inf);hi=-lo.copy()
    for i,j in ((0,1),(1,2),(2,0)):
        a,b=cuts[:,i],cuts[:,j];use=(a[:,0]>u)!=(b[:,0]>u)
        a,b=a[use],b[use];v=a[:,1]+(b[:,1]-a[:,1])*(u-a[:,0])/(b[:,0]-a[:,0])
        lo[use]=np.minimum(lo[use],v);hi[use]=np.maximum(hi[use],v)
    end=180.
    for i in np.argsort(lo):
        if lo[i]>end+1.e-5:break
        end=max(end,hi[i])
    return end


def shadow(image,u,end):
    step=.1
    v=np.arange(181.,end-1.25,step)
    pixels=(np.stack([np.full_like(v,u),v])-OFFSET[:,None])/SCALE
    g=gaussian_filter1d(map_coordinates(image,pixels[::-1],order=1),.50/step)
    lows,_=find_peaks(-g,prominence=1.5)
    for i in lows:
        if max(g[i:i+31])-g[i]>=1.5:
            return float(v[i]),'minimum lokalne'
    # Diffuse shading can saturate on the underside. Record the start of the
    # low plateau if its width is at least 0.8 source pixels.
    close=g<=g.min()+1.0
    for i in np.flatnonzero(close):
        if i+8<len(close) and np.all(close[i:i+9]):
            return float(v[i]),'początek ciemnego pasma'
    return None,'brak odrębnego minimum'


def compare(i2,i3,views2,views3):
    out=[]
    for u in (320,324,330,334,338,342,346,348):
        a,b=[np.interp(u,*line.T) for line in (UPPER,LOWER)]
        out.append({'u':u,'Ola':{'gora':a,'dol':b,'pas':b-a}})
    for label,stl,folder in [('I2',i2,views2),('I3',i3,views3)]:
        tri=projected(stl)
        imgs={}
        for n in ('skos-tof','boczne-skos-tof'):
            file=folder/(n+'.png')
            if label=='I2' and n=='boczne-skos-tof' and not file.is_file():
                file=Path(__file__).resolve().parent/'widoki/I2-boczne-skos-tof.png'
            imgs[n]=np.asarray(Image.open(file).convert('L'),float)
        for row in out:
            u=row['u'];edge=bottom(tri,u);result={'dol':round(edge,2)}
            for name,img in imgs.items():
                top,method=shadow(img,u,edge)
                result[name]={'gora':round(top,2) if top else None,'pas':round(edge-top,2) if top else None,'metoda':method}
            row[label]=result
    return out


if __name__=='__main__':
    here=Path(__file__).resolve().parent
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--i2',type=Path,default=here.parent/'02-uszy')
    p.add_argument('--i3',type=Path,default=here)
    p.add_argument('--widoki-i2',type=Path)
    p.add_argument('--widoki-i3',type=Path)
    p.add_argument('--json',type=Path)
    a=p.parse_args()
    result=compare(a.i2/'STL',a.i3/'STL',a.widoki_i2 or a.i2/'widoki',a.widoki_i3 or a.i3/'widoki')
    text=json.dumps(result,indent=2,ensure_ascii=False)
    if a.json:a.json.write_text(text,encoding='utf8')
    else:print(text)
