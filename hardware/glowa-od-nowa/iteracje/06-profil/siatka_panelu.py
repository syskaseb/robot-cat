"""Conforming linear subdivision of long orbital-slope facets before the rostral bend."""
import numpy as np
def refine(v,f):
    verts=np.asarray(v,dtype=float);faces=np.asarray(f,dtype=np.int32)
    for _ in range(7):
        edges,index=np.unique(np.sort(faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0,return_inverse=True)
        index=index.reshape(-1,3);a,b=verts[edges[:,0]],verts[edges[:,1]]
        mid=(a+b)/2;x,y,z=mid.T
        active=(x<-249)&(x>-291)&(abs(y)<38)&(z>164)&(z<217)&(np.linalg.norm(b-a,axis=1)>1.65)
        if not active.any():break
        ids=np.full(len(edges),-1,np.int32);ids[active]=np.arange(len(verts),len(verts)+active.sum())
        m=ids[index];code=(m>=0)@np.array([1,2,4]);out=[faces[code==0]]
        for j in range(3):
            rows=code==(1<<j)
            a,b,c=np.roll(faces[rows],-j,axis=1).T;h=m[rows,j]
            out.extend((np.c_[a,h,c],np.c_[h,b,c]))
            k=(j+1)%3;rows=code==((1<<j)|(1<<k))
            a,b,c=np.roll(faces[rows],-j,axis=1).T;h=m[rows,j];i=m[rows,k]
            out.extend((np.c_[b,i,h],np.c_[a,h,c],np.c_[h,i,c]))
        rows=code==7;a,b,c=faces[rows].T;h,i,j=m[rows].T
        out.extend((np.c_[a,h,j],np.c_[b,i,h],np.c_[c,j,i],np.c_[h,i,j]))
        verts=np.concatenate([verts,mid[active]]);faces=np.concatenate(out).astype(np.int32)
    return verts,faces
