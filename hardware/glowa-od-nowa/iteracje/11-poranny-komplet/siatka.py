"""Conforming local midpoint subdivision. Each new point stays on its original facet."""
import numpy as np
def refine(v,f):
    v=v.astype(float);f=f.copy()
    for _ in range(10):
        tri=v[f];lo=tri.min(1);hi=tri.max(1)
        region=(lo[:,0]<-206)&(hi[:,1]>-45)&(lo[:,1]<45)&(lo[:,2]<145)&(hi[:,2]>99)
        edges=np.sort(f[:,[[0,1],[1,2],[2,0]]],axis=2)
        length=np.linalg.norm(v[edges[:,:,1]]-v[edges[:,:,0]],axis=2)
        chosen=edges[region[:,None]&(length>1.8)]
        if not len(chosen):break
        def keys(e):return (e[...,0].astype(np.int64)<<32)+e[...,1]
        chosen=np.unique(chosen,axis=0);k=keys(chosen);ids=np.searchsorted(k,keys(edges))
        active=(ids<len(k))&(k[np.minimum(ids,len(k)-1)]==keys(edges));mid=ids+len(v)
        v=np.vstack([v,v[chosen].mean(1)]);n=active.sum(1);out=[f[n==0]]
        for i in range(3):
            j=(i+1)%3;l=(i+2)%3
            m=(n==1)&active[:,i];a,b,c=f[m][:,[i,j,l]].T;p=mid[m,i]
            out.extend([np.stack(q,axis=1) for q in [(a,p,c),(p,b,c)]])
            m=(n==2)&~active[:,i];a,b,c=f[m][:,[i,j,l]].T;p,q=mid[m][:,[j,l]].T
            out.extend([np.stack(t,axis=1) for t in [(p,c,q),(a,b,q),(b,p,q)]])
        a,b,c=f[n==3].T;p,q,r=mid[n==3].T
        out.extend([np.stack(t,axis=1) for t in [(a,p,r),(p,b,q),(r,q,c),(p,q,r)]])
        f=np.vstack(out)
    return v,f
