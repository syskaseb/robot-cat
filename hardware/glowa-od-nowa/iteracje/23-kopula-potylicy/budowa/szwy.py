"""Remove a sub-micron three-face fan when float export puts its tip on the opposite edge."""
import numpy as np
from podzial import intersections
from trimesh.triangles import closest_point
def remove_flat_fans(v,f,colors,other=()):
    for step in range(32):
        pairs=[intersections(g,f) for g in (v,*other)]
        hits=[h.reshape(-1) for h in pairs if len(h)]
        if not hits:return f,colors
        faces=np.unique(np.concatenate(hits));near=np.unique(f[faces])
        local=np.where(np.isin(f,near).any(1))[0]
        ring=set(f[local].ravel())
        best=None
        for i in ring:
            fs=local[(f[local]==i).any(1)]
            if len(fs)!=3 or ((f==i).any(1)).sum()!=3:continue
            edges=[]
            for tri in f[fs]:
                j=np.where(tri==i)[0][0];edges.append((tri[(j+1)%3],tri[(j+2)%3]))
            follow=dict(edges)
            if len(follow)!=3 or set(follow)!=set(follow.values()):continue
            p=edges[0][0];t=np.array([p,follow[p],follow[follow[p]]])
            orig=v[t].astype(float)
            miss=np.linalg.norm(closest_point(orig[None],v[i:i+1].astype(float))[0]-v[i])
            if miss>.002:continue
            count=len(np.intersect1d(fs,faces))
            if not count:continue
            rank=(miss,-count)
            if best is None or rank<best[0]:best=(rank,fs,t)
        if best is None:raise ValueError(('Nie udało się potwierdzić lokalnej naprawy',faces[:12]))
        rank,fs,t=best
        print('wachlarz 3 scian',rank,'mm',flush=True)
        f=np.vstack((np.delete(f,fs,axis=0),t))
        colors=np.vstack((np.delete(colors,fs,axis=0),colors[fs[0]]))
    raise ValueError('Niewygaszone pary')
