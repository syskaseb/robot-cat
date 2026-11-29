"""Split only crossed stock facets at a paint boundary; keep a source face for each child."""
import numpy as np
def split(v,f,warm,level):
    v=v.astype(float);score=level.copy()
    faces=f[warm];edge=np.unique(np.sort(faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1),axis=0)
    edge=edge[score[edge[:,0]]*score[edge[:,1]]<0]
    for a,b in edge:
        dist=np.linalg.norm(v[b]-v[a])
        frac=score[a]/(score[a]-score[b])
        if frac*dist<.004:score[a]=0
        if (1-frac)*dist<.004:score[b]=0
    edge=edge[score[edge[:,0]]*score[edge[:,1]]<0]
    aa,bb=edge.T
    frac=score[aa]/(score[aa]-score[bb]);pts=v[aa]+frac[:,None]*(v[bb]-v[aa])
    vv=np.vstack([v,pts]).astype('f');ss=np.r_[score,np.zeros(len(pts))]
    def key(a,b):return np.minimum(a,b).astype('int64')*len(v)+np.maximum(a,b)
    keys=key(aa,bb);ends=np.roll(f,-1,axis=1)
    ix=np.searchsorted(keys,key(f,ends));valid=ix<len(keys)
    valid &= keys[np.minimum(ix,len(keys)-1)]==key(f,ends)
    mask=np.any(valid,axis=1)
    children=[];parents=[]
    for i in np.flatnonzero(mask):
        face=f[i];cuts=np.flatnonzero(valid[i])
        if len(cuts)==1:
            k=cuts[0];a,b,c=np.roll(face,-k);p=len(v)+ix[i,k]
            out=[(a,p,c),(p,b,c)]
        elif len(cuts)==2:
            k=np.flatnonzero(~valid[i])[0];a,b,c=np.roll(face,-k);p=len(v)+ix[i,(k+1)%3];q=len(v)+ix[i,(k+2)%3]
            out=[(p,c,q),(a,b,q),(b,p,q)]
        else:raise ValueError('Trzy przecięte krawędzie.')
        children.extend(out);parents.extend([i]*len(out))
    ff=np.vstack([f[~mask],children]).astype('i')
    parent=np.r_[np.flatnonzero(~mask),parents]
    colour=warm[parent]&(ss[ff].mean(1)>0)
    # Every introduced point has a known parent edge; the float32 residual bounds shape error.
    err=np.linalg.norm(vv[len(v):].astype(float)-pts,axis=1)
    return vv,ff,colour,parent,float(err.max())
