"""Loft meridians from the designed cheek to the measured interface of the
pitch cover. Each meridian consists of two tangent circular arcs in X/radius."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from arc_design import biarc
from functools import lru_cache
from mesh_core import clean
CENTER_Z=154.
START=-203.
def terminal(z):
    q=np.clip((np.asarray(z)-154.)/57.,0,1)
    return -164.65+29.0*q*q*(3.-2.*q)

def table(field,origin,step):
    dims=field.shape
    x,y,z=[k+np.arange(n)*step for k,n in zip(origin,dims[::-1])]
    interp=RegularGridInterpolator((z,y,x),field,bounds_error=False,fill_value=-50.)
    angles=np.linspace(-np.pi,np.pi,181);radius=np.arange(0,138.01,.24)
    xs=np.arange(-207.,-113.,.36);limits=[]
    for a in angles:
        sn,cs=np.sin(a),np.cos(a)
        def hit(station):
            v=interp(np.c_[CENTER_Z+sn*radius,cs*radius,np.full(len(radius),station)])
            idx=np.flatnonzero((v[:-1]>=0)&(v[1:]<0))[-1]
            return radius[idx]+.24*v[idx]/(v[idx]-v[idx+1])
        r0=hit(START);slope=(hit(START-.65)-hit(START-2.65))/2.
        rz=56.8 if sn>=0 else 62.3
        re=1./np.sqrt((cs/75.0)**2+(sn/rz)**2)
        ze=CENTER_Z+re*sn;xe=float(terminal(ze))
        t1=-.26*max(0,sn)**2-.09
        slope0=slope
        pair=biarc([START,r0],[1,slope],[xe,re],[1,t1])
        points=np.vstack([e.points(101) for e in pair.edges])
        if sn>.01:
            # A broad overhead station shelters the moving ribbon; the dorsal
            # edge still meets the real sliding roof on the original tangent.
            xm=START+.70*(xe-START)
            rm=float(np.interp(xm,points[:,0],points[:,1]))+9.75*sn**3
            slope=float(np.interp(xm,points[1:,0],np.diff(points[:,1])/np.maximum(np.diff(points[:,0]),1.e-7)))
            tm=[1.,slope-.13*sn**3]
            a0=biarc([START,r0],[1,slope0],[xm,rm],tm)
            a1=biarc([xm,rm],tm,[xe,re],[1,t1])
            points=np.vstack([e.points(101) for e in a0.edges+a1.edges])
        if np.min(np.diff(points[:,0]))<-.001:raise ValueError('Non-monotone neck stations')
        rr=np.interp(xs,points[:,0],points[:,1])
        rr=np.where(xs>xe,re+t1*(xs-xe),rr);limits.append(rr)
    return angles,xs,np.asarray(limits)

def field_at(x,y,z,t):
    a,xx,rr=t
    angle=np.arctan2(z-CENTER_Z,y);rad=np.hypot(y,z-CENTER_Z)
    ai=np.clip((angle-a[0])/(a[1]-a[0]),0,len(a)-1.000001)
    xi=np.clip((x-xx[0])/(xx[1]-xx[0]),0,len(xx)-1.000001)
    i=ai.astype(int);j=xi.astype(int);fa=ai-i;fx=xi-j
    rim=(1-fa)*((1-fx)*rr[i,j]+fx*rr[i,j+1])+fa*((1-fx)*rr[i+1,j]+fx*rr[i+1,j+1])
    return np.minimum(rim-rad,terminal(z)+12.-x)

def aft_tool(zmax=229.0,offset=0.):
    # The inner terminal cap is removed to open the continuous internal bore.
    import manifold3d as mf
    zz=np.linspace(60.,zmax,160)
    polygon=np.vstack((np.c_[terminal(zz)+offset,zz],[-65.,zmax],[-65.,60.]))
    cross=mf.CrossSection([polygon],mf.FillRule.EvenOdd)
    slab=mf.Manifold.extrude(cross,224.).rotate([90,0,0]).translate([0,112.,0])
    from mesh_core import cylx
    ring=cylx(-180.,-70.,1.,0.,0.).scale([1.,78.7,65.7]).translate([0,0,152.6])
    return slab^ring
