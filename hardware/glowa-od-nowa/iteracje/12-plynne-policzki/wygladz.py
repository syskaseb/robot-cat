"""One least-squares cubic vertical section per cheek station. World millimetres."""
from pathlib import Path
import sys,numpy as np
from scipy.interpolate import RectBivariateSpline
from policzek import C,N,U,table
from pomiar import solid

def ease(q):
    q=np.clip(q,0.,1.)
    return q**3*(10.-15.*q+6.*q**2)

def build(source,dest):
    a=np.load(source);v=a['v'].astype(float);f=a['f']
    us=np.arange(-25.,30.1,1.);zs=np.arange(136.,168.1,.5)
    raw=table(solid(source),us,zs)
    if not np.isfinite(raw).all():raise ValueError('Nieciągły przekrój')
    low,high=139.,165.
    def col(z):return raw[:,int((z-zs[0])/.5),None]
    d0=(col(low+1)-col(low-1))/2
    d1=(col(high+1)-col(high-1))/2
    t=np.clip((zs-low)/(high-low),0.,1.)[None,:]
    # Fit one cubic rail through the entire height in the least-squares sense.
    # Blend into the original tangent over eight millimetres at both ends.
    h=(zs-151.)/15.
    coeff=np.polynomial.chebyshev.chebfit(h,raw.T,3)
    target=np.polynomial.chebyshev.chebval(h,coeff)
    chart=RectBivariateSpline(us,zs,raw)
    fair=RectBivariateSpline(us,zs,target-raw)
    p=v.copy();p[:,1]=abs(p[:,1]);p-=C
    u=p@U;z=v[:,2];s=p@N
    i=np.flatnonzero((u>-24)&(u<29)&(z>low)&(z<high)&(abs(v[:,1])>13))
    u,z,s=u[i],z[i],s[i]
    surf=chart.ev(u,z)
    taper=ease((u+24)/15)*ease((29-u)/17)*ease((z-low)/8)*ease((high-z)/8)
    taper*=ease((abs(v[i,1])-13)/8)*ease((s-surf+15)/8)
    normal=np.tile(N,(len(i),1));normal[:,1]*=np.sign(v[i,1])
    v[i]+=normal*(taper*fair.ev(u,z))[:,None]
    dest.parent.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(dest,v=v.astype('f'),f=f)
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
