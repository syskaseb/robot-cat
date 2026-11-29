"""Validate only the bridge, its neighboring optics, insert seat and mounting path."""
import hashlib,json,sys,zipfile
from pathlib import Path
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from mesh_core import readmesh
from stock_fit import collision
from head_parts import transform,eye_coordinate,local_field
from pysk import R
from sciana import sample
def run(base,new,oem,out):
    from optyka import check
    check(oem,new,out/'moduly.json')
    d={}
    for label,folder in [('I6',base),('I7',new)]:
        mask=readmesh(folder/'Maska.npz');q=np.load(folder/'Maska.npz');v=q['v'].astype(float);f=q['f']
        m=mn.meshFromFacesVerts(f,v.astype('f'))
        parts={n:readmesh(folder/(n+'.npz')) for n in ('Nos','Oko_Cam','Oko_ToF','Jarzmo','Potylica','Rygiel_nosa')}
        row={'pary_scian':len(mr.findSelfCollidingTriangles(m)),'sasiad_mm3':{n:round(collision(mask,p),7) for n,p in parts.items()}}
        row['pola_mm3']={}
        for n in ('Cam','ToF'):
            b,t,_=eye_coordinate(n);row['pola_mm3'][n]=round(collision(mask,transform(local_field(n),b,t)),7)
        row['wsuwy_mm3']={}
        for n,axis,travel in [('Nos',R@np.array([-1.,0,0]),25),('Rygiel_nosa',np.array([0.,1,0]),20)]:
            row['wsuwy_mm3'][n]=[[float(k),round(collision(parts[n].translate(axis*k),mask),7)] for k in np.r_[np.linspace(0,2,9),np.linspace(3,travel,16)]]
        d[label]=row
        if label=='I6':old=v.copy();faces=f.copy()
    assert np.array_equal(f,faces)
    disp=np.linalg.norm(v-old,axis=1);changed=disp>0
    q=readmesh(new/'Maska.npz');m=readmesh(base/'Maska.npz')
    t=old[f];u=v[f];ct=t.mean(1)
    def normals(tr):
        vec=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])
        return vec/np.maximum(np.linalg.norm(vec,axis=1)[:,None],1.e-20)
    a,b=normals(t),normals(u)
    ix=np.flatnonzero((disp[f].max(1)>.015)&(a[:,0]<-.35)&(ct[:,0]<-258.)&(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>.02))
    _,j=np.unique(np.floor(ct[ix]/1.45).astype(int),axis=0,return_index=True)
    rays=[]
    for i in ix[j]:
        first=sample(m,ct[i],a[i]);second=sample(q,u[i].mean(0),b[i])
        if first is not None and second is not None:rays.append([int(i),float(first),float(second)])
    r=np.asarray(rays);d['scianka']={'liczba':len(rays),'min_I6_I7_mm':r[:,1:].min(0).tolist(),'p05_mediana_p95':np.quantile(r[:,1:],[.05,.5,.95],axis=0).tolist(),'najcieńsza_para_I7':rays[r[:,2].argmin()]}
    d['zmiana']={'wierzcholki':int(changed.sum()),'trojkaty':int(changed[f].any(1).sum()),'x_min_max_mm':[(v-old)[:,0].min(),(v-old)[:,0].max()],'bbox_mm':[old[changed].min(0).tolist(),old[changed].max(0).tolist()]}
    (out/'montaz.json').write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
