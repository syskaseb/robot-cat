"""Compress the paired pinnae in their local section; retain the direction of their YZ rails."""
from pathlib import Path
import numpy as np,sys
from loft import distances,ease,JOINT,LEAN,Z0

def apply(folder):
    file=folder/'Potylica.npz'
    with np.load(file) as data:
        v,f=data['v'].copy(),data['f']
    x,y,z=v.astype(float).T; s=abs(y)
    # A YZ column above the transverse dome is free ear. The broad collar
    # follows the native base to zero motion at the locking interface.
    height=z-263.7+.00755*s*s
    w=ease((height+12.)/17.)*ease((s-22.)/18.)
    w*=ease((x-(JOINT+LEAN*(z-Z0))-4.5)/15.)
    i=np.where((w>0)&(z>211.73))[0]
    od,ed=distances(s[i],z[i])
    mid=-194.1+.60*(s[i]-62.)-.215*(z[i]-264.)
    radius=8.55+.035*(267.-z[i])
    cup=8.25*(1.-np.exp(-(np.maximum(ed-2.7,0.)/6.5)**2))
    # Front rail and floor serve as the pivot. The support at the edge is
    # thinned together with the back; no new cavity or blind channel is cut.
    pivot=mid-radius*(1.-np.exp(-(np.maximum(od,0.)/2.1)**2))+cup
    factor=.52+.055*ease(ed/8.)
    dx=(1-factor)*(pivot-x[i])-.17*(s[i]-67.)
    v[i,0]+=(w[i]*dx).astype('f')
    np.savez_compressed(file,v=v,f=f)

if __name__=='__main__':apply(Path(sys.argv[1]))
