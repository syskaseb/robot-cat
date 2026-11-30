"""Front of 40394. Lengths are assembled millimetres, angles measured in projection."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicHermiteSpline,PchipInterpolator
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from geometria import mesh,ease
from naprawa_lokalna import resolve

LEVEL=np.array([230.,247.,259.564,291.16,322.76])
OUT=np.array([230.,250.,263.59,275.07,286.55])
SLOPE=np.array([1.,1.27,.48,.34,.38])
HEIGHT=CubicHermiteSpline(LEVEL,OUT,SLOPE)
def height(z):return np.where(z>230.,HEIGHT(np.clip(z,230.,323.)),z)

def profile(base):
    a=np.load(base/'Potylica.npz');m=mesh(a['v'],a['f']);v=a['v']
    tips=[];rails=[]
    for sign in (-1,1):
        half=v[sign*v[:,1]>20];tip=float(half[:,2].max());tips.append(tip)
        zs=np.r_[np.arange(268.,tip-.55,.5),tip-.31,tip-.12,tip-.04]
        cuts=[]
        for z in zs:
            p=np.vstack(m.slice(z).to_polygons());y=sign*p[:,1];y=y[y>12.]
            cuts.append([min(y),max(y)])
        cuts=np.array(cuts)
        # Extend the straight sides beneath the exposed portion into the root.
        low=np.array([np.polyval(np.polyfit(zs[:18],cuts[:18,i],1),228.) for i in range(2)])
        rails.append(PchipInterpolator(np.r_[228.,zs],np.vstack([low,cuts]),axis=0))
    return tips,rails

def transform(v,definition,design):
    tips,rails=definition;w=v.astype(float).copy();x,y,z=w.T
    hnew=height(z);abs_y=np.abs(y)
    for side,tip,rail in zip((-1,1),tips,rails):
        use=(side*y>0)&(z>230.)
        if not use.any():continue
        h=z[use];width=abs_y[use]
        old=rail(np.clip(h,228,tip-.04));lo,hi=old.T
        apex=height(tip)
        u=np.maximum((apex-hnew[use])/(apex-OUT[2]),0.)
        # Front sections are fitted to the mean of the two actual outlines.
        # A rounded cap and two smooth sides share the apex.
        def bound(k):
            a,b,c=design[k];t=u.clip(0,1)
            return design['apex']+a*np.sqrt(t)+b*t+c*t**1.5+np.maximum(u-1,0)*(.5*a+b+1.5*c)
        lower,upper=bound('inner'),bound('outer')
        q=(width-lo)/(hi-lo)
        yt=lower+q*(upper-lower)
        blend=ease((h-230.)/29.)*ease((width-6.)/20.)
        w[use,1]=side*(width+(yt-width)*blend)
        w[use,0]=x[use]+(-195.7-x[use])*.25*ease((h-230.)/48.)*ease((width-13.)/24.)
    w[:,2]=hnew
    return w.astype('f')

def support(v,f,baseline):
    # The backing of the nose follows the inner wall of I13 above the plug.
    # Every vertex bordering a visible face and its neighboring surface strip
    # is kept fixed. Physical socket faces already fixed in F stay fixed.
    v=v.astype(float);baseline=baseline.astype(float)
    t=v[f];center=t.mean(1);normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    normal/=np.maximum(1.e-9,np.linalg.norm(normal,axis=1))[:,None]
    x,y,z=center.T;roi=(abs(y)<44)&(z>141)&(z<177)&(x<-240)
    m=mesh(v,f);seen=np.zeros(len(f),dtype=bool)
    for direction in [(-1,0,0),(-1,-.6,.15),(-1,.6,.15),(-1,0,.6),(-1,0,-.5)]:
        d=np.array(direction,dtype=float);d/=np.linalg.norm(d)
        for i in np.flatnonzero(roi&~seen&(normal@d>.03)):
            p=center[i];h=m.ray_cast(p+85*d,p-.015*d)
            if h and np.linalg.norm(np.array(h[0].position)-p)<.018:seen[i]=True
    pins=np.unique(f[seen]);edges=np.unique(np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    graph=csr_matrix((np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1),(edges[:,0],edges[:,1])),shape=(len(v),len(v)))
    distance=dijkstra(graph,directed=False,indices=pins,min_only=True)
    x,y,z=baseline.T
    region=ease((z-143.)/6)*ease((174.-z)/6)*ease((40.-abs(y))/10)
    growth=np.maximum(0.,baseline[:,0]-v[:,0])
    weight=ease(distance/4.)*region*ease(growth/.6)
    out=v+(baseline-v)*weight[:,None]
    assert np.array_equal(out[pins],v[pins])
    return out.astype('f')

def build(original,out,base,design):
    out.mkdir(exist_ok=True,parents=True)
    definition=profile(base);params=json.loads(design.read_text(encoding='utf8'))
    for n in ('Maska','Potylica'):
        a=np.load(base/(n+'.npz'));v,f=a['v'],a['f']
        if n=='Potylica':v=resolve(v,f)
        else:v=support(v,f,np.load(original/'Maska.npz')['v'])
        w=transform(v,definition,params)
        np.savez_compressed(out/(n+'.npz'),v=w,f=f)
        print(n,round(float(np.linalg.norm(w-v,axis=1).max()),3),flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:5]))
