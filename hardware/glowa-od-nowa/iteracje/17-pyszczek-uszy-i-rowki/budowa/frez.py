"""Adaptive local triangulation of the outer face, followed by round-bottom flutes."""
from pathlib import Path
import numpy as np,sys,json,shutil
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from geometria import ease
from linie import norm
def refine(v,f,lines):
    tree=cKDTree(lines)
    for it in range(13):
        tri=v[f];center=tri.mean(1);radius=np.linalg.norm(tri-center[:,None,:],axis=2).max(1)
        near=np.flatnonzero(tree.query(center)[0]<1.35+radius)
        tri=tri[near];near=near[np.max(np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2),axis=1)>.32]
        if not len(near):break
        edges=np.concatenate([f[near][:,[0,1]],f[near][:,[1,2]],f[near][:,[2,0]]])
        edges=np.unique(np.sort(edges,axis=1),axis=0)
        p0,p1=v[edges[:,0]],v[edges[:,1]]
        mid=(p0+p1)*.5;length=np.linalg.norm(p1-p0,axis=1)
        sel=(length>.32)&(tree.query(mid)[0]<1.34+.5*length)
        edges=edges[sel]
        if not len(edges):break
        # The same midpoint belongs to both incident triangles, including
        # those outside the work area. No new boundary or T-junction.
        nv=len(v);v=np.concatenate([v,mid[sel]])
        key=edges[:,0].astype('int64')*nv+edges[:,1]
        idx=np.argsort(key);keys=key[idx];mid_id=nv+idx
        def lookup(a,b):
            k=np.minimum(a,b).astype('int64')*nv+np.maximum(a,b)
            q=np.minimum(np.searchsorted(keys,k),len(keys)-1)
            return np.where(k==keys[q],mid_id[q],-1)
        a,b,c=f.T;ab,bc,ca=lookup(a,b),lookup(b,c),lookup(c,a)
        count=(ab>=0).astype('i')+(bc>=0)+(ca>=0)
        rows=[f[count==0]]
        for x,y,z,j,k,l in [(a,b,c,ab,bc,ca),(b,c,a,bc,ca,ab),(c,a,b,ca,ab,bc)]:
            s=(count==1)&(j>=0)
            rows.extend([np.c_[x[s],j[s],z[s]],np.c_[j[s],y[s],z[s]]])
            s=(count==2)&(j>=0)&(k>=0)
            rows.extend([np.c_[j[s],y[s],k[s]],np.c_[x[s],j[s],k[s]],np.c_[x[s],k[s],z[s]]])
        s=count==3
        rows.extend([np.c_[a[s],ab[s],ca[s]],np.c_[ab[s],b[s],bc[s]],np.c_[ca[s],bc[s],c[s]],np.c_[ab[s],bc[s],ca[s]]])
        f=np.concatenate(rows).astype('i')
    return v,f
def cut(base,out,segments):
    out.mkdir(parents=True,exist_ok=True)
    a=np.load(base/'Maska.npz');v,f=refine(a['v'].astype(float),a['f'],np.concatenate([p for _,_,p,_,_,_,_ in segments]))
    amp=np.zeros(len(v));du=np.zeros_like(v)
    # Use the actual external surface normal sampled along the path.
    for name,side,path,normal,depth,width,unused in segments:
        no=norm(gaussian_filter1d(normal,2.,axis=0,mode='nearest'))
        ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        taper=ease(ar/(1.45 if name!='wasy_gora' else .75))*ease((ar[-1]-ar)/(8.8 if name=='wasy_dol' else (5. if name=='policzek' else 1.65)))
        depth=depth*taper
        q=cKDTree(path);ds,ids=q.query(v);use=np.flatnonzero(ds<width+.60)
        if not len(use):continue
        pos=v[use]
        dirs=path[1:]-path[:-1]
        def eval_at(j):
            t=np.clip(np.sum((pos-path[j])*dirs[j],axis=1)/np.maximum(np.sum(dirs[j]**2,axis=1),1.e-12),0,1)
            dif=pos-path[j]-t[:,None]*dirs[j];d=np.linalg.norm(dif,axis=1)
            n=norm(no[j]*(1-t[:,None])+no[j+1]*t[:,None])
            val=((1-t)*depth[j]+t*depth[j+1])*np.maximum(1.-(d/width)**2,0.)**1.45
            return val,n
        j=np.clip(ids[use]-1,0,len(dirs)-1);k=np.clip(ids[use],0,len(dirs)-1)
        d1,n1=eval_at(j);d2,n2=eval_at(k);choose=d1>d2
        d=np.where(choose,d1,d2);n=np.where(choose[:,None],n1,n2)
        chosen=d>amp[use];u=use[chosen];amp[u]=d[chosen];du[u]=d[chosen,None]*n[chosen]
    np.savez_compressed(out.parent/'bez-rowkow.npz',v=v.astype('f'),f=f)
    np.savez_compressed(out/'Maska.npz',v=(v-du).astype('f'),f=f)
    np.save(out/'Maska-rgba.npy',np.tile(np.array([255,53,52,51],dtype=np.uint8),(len(f),1)))
    for n in ('Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz'):shutil.copyfile(base/n,out/n)
    print('triangles',len(f),'vertices cut',sum(amp>.001),'deepest',amp.max(),flush=True)
