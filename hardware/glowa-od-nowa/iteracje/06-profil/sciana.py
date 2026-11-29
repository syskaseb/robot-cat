"""Paired perpendicular thickness rays on matching exterior triangles of the chosen deformation."""
from pathlib import Path
import json,sys,numpy as np
from mesh_core import readmesh
from model import transform

def sample(m,p,n):
    h=m.ray_cast(p+.16*n,p-.16*n)
    if not h:return None
    hit=min(h,key=lambda q:np.linalg.norm(q.position-p))
    if np.linalg.norm(hit.position-p)>.15:return None
    n=np.asarray(hit.normal);x=np.asarray(hit.position)
    cross=m.ray_cast(x+.008*n,x-28*n)
    if len(cross)<2 or np.linalg.norm(cross[0].position-x)>.026 or np.dot(n,cross[1].normal)>-.56:return None
    return np.linalg.norm(cross[1].position-x)
def run(base,trial,out):
    result={}
    for name in ('Maska','Potylica'):
        original=np.load(base/(name+'.npz'));v=original['v'];f=original['f'];t=v[f];ct=t.mean(1)
        move=transform(name,ct);changed=np.linalg.norm(ct-move,axis=1)>.1
        v1=transform(name,v)[f];nc=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn=np.cross(v1[:,1]-v1[:,0],v1[:,2]-v1[:,0])
        size=np.linalg.norm(nc,axis=1);n=nc/np.maximum(size,1e-12)[:,None];n1=nn/np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]
        direction=-1 if name=='Maska' else 1
        sel=np.flatnonzero(changed&(size>.20)&((direction*n[:,0]>.5)|(n[:,1]*np.sign(ct[:,1])>.65)))
        _,idx=np.unique(np.floor(ct[sel]/3.5).astype(int),axis=0,return_index=True);rows=[]
        old,new=[readmesh(s/(name+'.npz')) for s in (base,trial)]
        for i in sel[idx]:
            a=sample(old,ct[i],n[i]);b=sample(new,v1[i].mean(0),n1[i])
            if a is not None and b is not None:rows.append([*ct[i].astype(float).round(4).tolist(),float(a),float(b)])
        arr=np.array(rows);result[name]={'n':len(rows),'min_I5':arr[arr[:,3].argmin()].round(4).tolist(),'min_I6':arr[arr[:,4].argmin()].round(4).tolist(),'p05_mediana_p95_I5_I6':np.quantile(arr[:,3:],[.05,.5,.95],axis=0).round(4).tolist()}
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
