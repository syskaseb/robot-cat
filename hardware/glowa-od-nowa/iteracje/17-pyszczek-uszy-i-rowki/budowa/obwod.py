from pathlib import Path
import numpy as np,sys
from scipy.spatial import ConvexHull
from stok import TO_WORLD,TO_LOCAL,CENTER
from osadzenie import R,T
from mesh_core import readmesh
B=R@TO_WORLD[:,:3];off=R@TO_WORLD[:,3]+T
BACK=np.c_[B.T,-B.T@off]
def charts(path):
    m=readmesh(path/'Maska.npz').transform(BACK);nose=readmesh(path/'Nos.npz').transform(BACK)
    a=np.load(path/'Nos.npz')['v'].astype(float);local=(a-off)@B
    hull=ConvexHull(local[local[:,0]<-286.,1:]-[0,CENTER])
    def radius(theta):
        d=np.stack([np.cos(theta),np.sin(theta)],-1)
        return 1./np.max(d@(hull.equations[:,:2].T/-hull.equations[:,2]),axis=-1)
    def xat(sh,t,r):
        y=r*np.cos(t);z=CENTER+r*np.sin(t)
        h=sh.ray_cast([-358,y,z],[-228,y,z])
        return h[0].position[0] if h else np.nan
    return m,nose,radius,xat
if __name__=='__main__':
    m,n,r,cast=charts(Path(sys.argv[1]))
    for deg in [-90,-65,-40,-20,0,20,40,60,90,120,165]:
        t=np.deg2rad(deg);rr=r(t)
        hits=[cast(n,t,rr+dr) for dr in [-1.,-.6,-.3,-.08]]
        hs=[cast(m,t,rr+dr) for dr in [.2,.45,.65,1,1.5,2,3,4,5,7,10,14,18,23]]
        print(deg,round(rr,2),np.round(hits,2),np.round(hs,2))
