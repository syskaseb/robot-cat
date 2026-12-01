"""Front of the removable nose. Work in the insertion frame of the existing bearing."""
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull
from stok import SEAT, CENTER
from obwod import B,off

def ease(a):
    t=np.clip(a,0.,1.)
    return t*t*(3.-2.*t)

def build(input_path,output_path):
    src=np.load(input_path); world=src['v']; faces=src['f']
    original=(world.astype(float)-off)@B
    x,y,z=original.T; yz=original[x < SEAT-.7,1:]
    # The upper and lower intersections of one section through the original cap.
    eq=ConvexHull(yz).equations
    lower=eq[eq[:,1]<-1.e-6]
    bottom=np.max((-lower[:,0,None]*y-lower[:,2,None])/lower[:,1,None],axis=0)
    width=np.abs(y)
    # Bottom of each alar wing, rising to the nostril then dipping toward the outer end.
    stations=[0.,2.3,3.55,4.35,5.,5.8,6.65,7.55,8.35,9.3,10.6,12.1]
    heights=[-8.75,-7.70,-6.30,-4.89,-2.62,-1.16,-.33,-.54,-1.10,-1.14,.36,3.7]
    design=CENTER+PchipInterpolator(stations,heights)(np.minimum(width,12.1))
    top=CENTER+4.65
    span=np.maximum(top-bottom,.02)
    rise=np.clip(design-bottom,0,.81*span)*ease((11.65-width)/1.20)
    # Integrate a positive vertical scale. The terminal derivative at the top is one.
    k=1.-rise/span; a=np.ones_like(k)*.01
    for _ in range(10):
        den=-np.expm1(-a)
        a=np.clip(a-(a/den-1/k)/((den-a*np.exp(-a))/den**2),.00001,9.)
    t=np.clip((z-bottom)/span,0,1)
    target=bottom+rise+k*span*np.expm1(a*t)/np.expm1(a)
    dz=np.where((z<top)&(rise>1.e-5),target-z,0.)
    # All features of the tongue/keeper lie behind the seating plane.
    dz*=ease((SEAT+.01-x)/.01)
    # Move the bearing-side outline too, except where supported by the actual tongue.
    cap=(x<=SEAT+.0002)&(x>SEAT-.015)&(width>4.45)
    dz[cap]=np.where((z[cap]<top)&(rise[cap]>1.e-5),target[cap]-z[cap],0)
    drop=np.minimum(np.maximum(bottom-design,0.),1.35)*ease((width-7.)/1.5)*ease((11.65-width)/1.)
    dz-=drop*(1-ease(t))*np.clip((SEAT-1.6-x)/9.,0.,1.)
    new_z=z+dz
    across=width-5.95
    h=z-CENTER-1.30-.26*across
    old_relief=4.55*np.maximum(1.-((across/2.95)**2+(h/(1.68-.20*np.tanh(across)))**2)/2.6,0.)**3
    # Open, rounded nostril whose deepest surface runs out at the underside of the wing.
    radial=((width-6.85)/3.18)**2+((new_z-CENTER+.15-.12*(width-6.85))/2.15)**2
    new_relief=5.20*np.maximum(1-radial/2.2,0.)**3
    anterior=np.clip((SEAT-1.6-x)/12.,0.,1.)*ease((CENTER+6.05-z)/1.35)
    dx=(new_relief-old_relief)*anterior
    changed=(np.abs(dx)+np.abs(dz)>1.e-7)
    moved=world.copy(); p=original[changed].copy()
    p[:,0]+=dx[changed];p[:,2]+=dz[changed]
    moved[changed]=(p@B.T+off).astype(world.dtype)
    np.savez_compressed(output_path,v=moved,f=faces)
    print('moved',changed.sum(),'max dx/dz',np.max(abs(dx)),np.max(abs(dz)),'total',len(moved))

if __name__=='__main__':
    import sys
    build(*map(Path,sys.argv[1:3]))
