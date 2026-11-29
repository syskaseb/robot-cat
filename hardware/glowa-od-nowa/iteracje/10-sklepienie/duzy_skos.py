"""Large left p.6 view, same eye/nose registration as I3–I9, posterior edge only."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
from profil import parts
S=.27223556437297697
ORIGIN=np.array([244.38281647001497,23.90104764888096])
ROWS=(100,104,108,112,116,120,124,130,136,140,144,148,152,156,160)
def traces(ms):
    direction=np.array([-.8,-.58,.155]);direction/=np.linalg.norm(direction)
    right=np.cross([0,0,1.],direction);right/=np.linalg.norm(right);up=np.cross(direction,right)
    byrow={v:[] for v in ROWS}
    for n,(verts,f) in ms.items():
        pp=((verts-[-228,0,209])@np.stack([right,-up]).T*(740/260)+[380,370])*S+ORIGIN
        edges=np.unique(np.sort(f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
        p,q=pp[edges[:,0]],pp[edges[:,1]]
        for h in ROWS:
            k=(p[:,1]>h)!=(q[:,1]>h)
            if not k.any():continue
            a,b=p[k],q[k]
            u=a[:,0]+(h-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1])
            byrow[h].append([float(u.max()),n])
    return [max(byrow[h]) for h in ROWS]
def run(pkg,base,new,out):
    im=np.array(Image.open(pkg/'referencja/oryginal-plansza.png').convert('L'),dtype=float)
    sources={}
    for threshold in [95,115,140]:
        edge=[]
        for h in ROWS:
            a=im[h];i=next(i for i in range(421,468) if a[i]<threshold and (a[i+1:i+5]>=threshold).all())
            edge.append(i+(threshold-a[i])/(a[i+1]-a[i]))
        sources[str(threshold)]=edge
    data={'y_planszy':ROWS,'Ola':sources,'skala':S,'przesuniecie':ORIGIN.tolist()}
    for n,folder in [('I9',base),('I10',new)]:data[n]=traces(parts(folder,base))
    (out/'duzy-skos.json').write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
