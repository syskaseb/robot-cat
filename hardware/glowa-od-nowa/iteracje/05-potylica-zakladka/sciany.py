"""Paired normal thickness rays on moving side panels and separate rays on the new overlap."""
from pathlib import Path
import sys,json,numpy as np
from mesh_core import readmesh
from zakladka import coordinates
def cross(m,at,x,z,sign):
    hits=m.ray_cast([x,sign*115,z],[x,0,z])
    if not hits:return None
    h=min((q for q in hits if q.normal[1]*sign>.35),key=lambda q:abs(q.position[1]-at),default=None)
    if h is None or abs(h.position[1]-at)>1.2:return None
    p=np.asarray(h.position);n=np.asarray(h.normal)
    hs=m.ray_cast(p+.008*n,p-28*n)
    if len(hs)<2 or np.linalg.norm(np.asarray(hs[0].position)-p)>.025:return None
    if np.dot(n,hs[1].normal)>-.60:return None
    return float(np.linalg.norm(hs[1].position-p))
def run(base,trial):
    result={}
    for name in ('Potylica',):
        old=readmesh(base/(name+'.npz'));new=readmesh(trial/(name+'.stl'));rows=[]
        for x in np.arange(-199.3,-124,2.3):
            for z in np.arange(103.4,157,1.65):
                for s in (-1,1):
                    hs=old.ray_cast([x,s*115,z],[x,0,z])
                    if not hs:continue
                    h=hs[0];p=np.array(h.position);v=coordinates(p[None,:],name)[0]
                    if np.linalg.norm(v-p)<.1:continue
                    a=cross(old,p[1],x,z,s);b=cross(new,v[1],v[0],v[2],s)
                    if a is not None and b is not None: rows.append([*np.round(p,3),round(a,4),round(b,4)])
        result[name]={'liczba':len(rows),'minimum_stare':min(rows,key=lambda l:l[-2]),'minimum_nowe':min(rows,key=lambda l:l[-1]),'kwantyle':np.quantile(np.asarray(rows)[:,3:],[.05,.5,.95],axis=0).tolist()}
        print(name,result[name],flush=True)
    from powrot import liner
    new=readmesh(trial/'Oslona_Yaw.stl');l=liner();values=[]
    for x in np.arange(-179,-154,1.4):
        for z in np.arange(113,158,1.5):
            h=l.ray_cast([x,-100,z],[x,0,z])
            if h:
                a=cross(new,h[0].position[1],x,z,-1)
                if a:values.append(a)
    result['powrot']={'liczba':len(values),'min_mm':min(values),'mediana_mm':float(np.median(values))}
    (trial/'sciana.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
