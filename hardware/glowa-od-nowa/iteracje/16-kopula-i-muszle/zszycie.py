"""Close the two sections at the exact boundaries left by the two cutting planes."""
from pathlib import Path
import numpy as np,sys,json,trimesh
from scipy.spatial.distance import cdist
from loft import Z0,Z1,mesh
def weld(v,f):
    w,inv=np.unique(np.asarray(v,'f'),axis=0,return_inverse=True);f=inv[f];keep=(f!=np.roll(f,1,axis=1)).all(1);return w,f[keep]
def piece(arr,z,keep_high):
    nrm=1 if keep_high else -1
    m=mesh(arr['v'],arr['f']).trim_by_plane([0,0,nrm],nrm*z)
    a=m.to_mesh();v,f=weld(a.vert_properties[:,:3],a.tri_verts)
    f=f[~np.all(np.abs(v[f,2]-z)<2.e-5,axis=1)]
    e=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
    _,inv,counts=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
    b=e[counts[inv]==1];succ=dict(b);loops=[]
    while succ:
        k=next(iter(succ));r=[k];p=succ.pop(k)
        while p!=k:r.append(p);p=succ.pop(p)
        loops.append(np.array(r))
    print('boundary loops',[(len(q),v[q].min(0),v[q].max(0)) for q in loops],flush=True)
    assert len(loops)==1
    return v,f,loops[0]
def anchor(v,q,n):
    p=v[q];hit=np.flatnonzero((p[:,1]>0)!=(np.roll(p[:,1],-1)>0))
    k=hit[np.argmin(p[hit,0])] if n=='Maska' else hit[np.argmax(p[hit,0])]
    if abs(p[(k+1)%len(q),1])<abs(p[k,1]):k=(k+1)%len(q)
    return np.roll(q,-k)
def bridge(p1,r1,p2,r2):
    # Ordered minimum-length strip, with a penalty for joining the inside
    # to the outside of either thin wall. Both section rims remain exact.
    a=p1[np.r_[r1,r1[0]]].astype(float);b=p2[np.r_[r2,r2[0]]].astype(float)
    def tang(p):
        t=np.roll(p[:-1],-1,axis=0)-np.roll(p[:-1],1,axis=0)
        t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1.e-10);return np.vstack([t,t[0]])
    costs=cdist(a[:,:2],b[:,:2])+1.25*(1.-tang(a)@tang(b).T)
    na,nb=costs.shape;move=np.empty((na,nb),bool)
    dist=costs[0].cumsum();move[0,:]=False
    for i in range(1,na):
        new=np.empty(nb);new[0]=dist[0]+costs[i,0];move[i,0]=True
        for j in range(1,nb):
            up=dist[j]<=new[j-1];move[i,j]=up;new[j]=costs[i,j]+(dist[j] if up else new[j-1])
        dist=new
    i,j=na-1,nb-1;faces=[];r1=np.r_[r1,r1[0]];r2=np.r_[r2,r2[0]]+len(p1)
    while i or j:
        if move[i,j] and i:faces.append((r1[i],r1[i-1],r2[j]));i-=1
        else:faces.append((r1[i],r2[j-1],r2[j]));j-=1
    return np.array(faces)
def run(work,out):
    out.mkdir(exist_ok=True,parents=True)
    for n in ('Maska','Potylica'):
        v1,f1,q1=piece(np.load(work/(n+'-dol.npz')),212.81,False)
        v2,f2,q2=piece(np.load(work/(n+'-gora.npz')),Z1,True)
        q1=anchor(v1,q1,n);q2=anchor(v2,q2[::-1],n)
        mid=bridge(v1,q1,v2,q2)
        v,f=weld(np.vstack([v1,v2]),np.vstack([f1,f2+len(v1),mid]));used,idx=np.unique(f,return_inverse=True);v,f=v[used],idx.reshape(-1,3)
        m=trimesh.Trimesh(v,f,process=False);print(n,len(f),m.is_watertight,m.is_winding_consistent,m.body_count,flush=True)
        assert m.is_watertight and m.is_winding_consistent and m.body_count==1
        np.savez_compressed(out/(n+'.npz'),v=v,f=f.astype('i'))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
