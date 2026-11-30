"""Replace the one malformed five-sided grey patch using its original boundary."""
from pathlib import Path
import numpy as np,sys,trimesh,json
from scipy.spatial import Delaunay
from shapely.geometry import Polygon
def run(src,dst):
    dst.mkdir(exist_ok=True,parents=True)
    for n in ('Maska','Potylica'):
        a=np.load(src/(n+'.npz'));v,f,p=a['v'],a['f'],a['parent']
        if n=='Potylica':
            centers=[[-154.0479,60.5114,252.5804],[-157.4764,60.8424,257.9147]]
            local=np.minimum.reduce([np.linalg.norm(v-c,axis=1) for c in centers])<1.
            sel=local[f].any(1);r=f[sel]
            e=np.vstack([r[:,[0,1]],r[:,[1,2]],r[:,[2,0]]]);_,inv,counts=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
            edge=e[counts[inv]==1];loop=[int(edge[0,0])]
            for _ in range(len(edge)-1):loop.append(int(edge[edge[:,0]==loop[-1],1].item()))
            assert len(edge)==5 and len(set(loop))==len(edge)
            q=v[loop].astype(float);base=np.linalg.svd(q-q.mean(0),full_matrices=False)[2][:2]
            uv=(q-q.mean(0))@base.T;polygon=Polygon(uv);faces=[]
            for tri in Delaunay(uv).simplices:
                if polygon.covers(Polygon(uv[tri]).representative_point()):faces.append(tri)
            assert len(faces)==3
            new=np.array(loop)[faces].astype('i');edges=[(int(i),int(j)) for row in new for i,j in zip(row,np.roll(row,-1))]
            if tuple(edge[0]) not in edges:new=new[:,::-1]
            f=np.concatenate([f[~sel],new]);p=np.r_[p[~sel],np.repeat(p[sel][0],len(new))]
            print('43 old triangles; 3 faces',new,flush=True)
        u,inv=np.unique(f,return_inverse=True);v,f=v[u],inv.reshape(-1,3)
        m=trimesh.Trimesh(v,f,process=False);assert m.is_watertight and m.is_winding_consistent and m.body_count==1
        np.savez_compressed(dst/(n+'.npz'),v=v,f=f.astype('i'),parent=p)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
