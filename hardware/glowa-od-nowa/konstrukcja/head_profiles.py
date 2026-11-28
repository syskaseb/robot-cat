"""Dimensions of the author's p.6 drawing. Local side coordinates in original pixels.
Each record is a circular arc, a straight segment, or a pair of tangent circular arcs.
Convert to millimetres by ONE similarity for each view. No point-fitting at run time."""
import numpy as np
from math import atan2, degrees, radians, cos, sin
from dataclasses import dataclass

SF=80./21.
SS=SF*(39.-4.25)/(41.-7.5)
# Installation origin, chosen to place the cheeks ahead of the shoulder and above its cover.
HEAD_DX=-22.
HEAD_DZ=48.
NOSE_DX=-5.6
EX=-209.+HEAD_DX
EZ=142.+HEAD_DZ
def wx(u):return EX+(np.asarray(u)-24)*SS
def wz(v):return EZ+(41-np.asarray(v))*SS
from arc_design import arc, biarc, line, Edge, unpack
from functools import lru_cache
def curve(p,t0,h0,q,t1,h1):
    return biarc(p,t0,q,t1,h1/h0)

def left_arc(center,r,y0,y1):
    def angle(y):
        return degrees(atan2(y-center[1],-np.sqrt(r*r-(y-center[1])**2)))%360
    return Edge('arc',np.array([center,[r,angle(y0)],[angle(y1),0]]))
def join(a,b,h0,h1):
    return curve(a.ends()[1],a.tangents()[1],h0,b.ends()[0],b.tangents()[0],h1)
def make_sketch(ref):
    arcs=ref['bok']['luki'];arcs=list(arcs.values()) if isinstance(arcs,dict) else arcs
    def a(i,y0,y1):return left_arc(arcs[i]['srodek_px'],arcs[i]['promien_px'],y0,y1)
    c=a(0,26,41);g=a(1,43,48.55);m=a(2,50.1,59.8)
    nr=join(g,m,.72,.64)
    flat=line([21.4,60.66],[32.4,61.43])
    master=[c,join(c,g,.70,.69),g,nr,m,join(m,flat,1.0,1.4),flat]
    # The skull proper retreats behind the paired muzzle ovals below eye height.
    top=(38.5,22.20);bottom=(32.4,61.43);back=(58.25,42)
    crown=curve(top,[-1,0],4.9,c.ends()[0],c.tangents()[0],3.8)
    jaw=curve(c.ends()[1],c.tangents()[1],4.6,[16.65,51.4],[.26,1],3.55)
    lower=curve(jaw.ends()[1],jaw.tangents()[1],5.9,bottom,[1,0],8.8)
    def back_edges(top,bottom,back):
        return [curve(top,[1,0],9.2,back,[0,1],9.65),curve(back,[0,1],9.8,bottom,[-1,0],10.3)]
    skull=([crown,c,jaw,lower],back_edges(top,bottom,back))
    # One uninterrupted sagittal keel from forehead through nose to chin.
    # The underside goes straight into the short B--K segment on the source.
    # Offset the two source radii as entire arcs; connect their tangents across
    # the short nose transition. The measured original is retained in Wzor_boku.
    def moved(e,dx,dy):
        p=e.p.copy();p[0]+=[dx,dy];return Edge('arc',p)
    g=moved(g,NOSE_DX/SS,0)
    nr_lower=moved(m,NOSE_DX/SS,.9)
    nr=join(g,nr_lower,.82,.78)
    flat=line([20.5,61.6],[31.5,62.37])
    lower_bottom=(31.5,62.37)
    # The median bridge stays underneath the broad forehead until the nasal approach.
    bridge_top=curve(top,[-1,0],4.2,[21.5,38.2],[-.45,1],3.45)
    bridge_lower=curve(bridge_top.ends()[1],bridge_top.tangents()[1],2.6,g.ends()[0],g.tangents()[0],1.8)
    median=([bridge_top,bridge_lower,g,nr,nr_lower,join(nr_lower,flat,1.,1.4),flat],back_edges(top,lower_bottom,back))
    return {'Wzor_boku':unpack(master),'Czaszka':tuple(map(unpack,skull)),'Profil_posrodkowy':tuple(map(unpack,median))}
def rail(edges):
    a=np.vstack([e.points(161) for e in edges]);i=np.argsort(a[:,1],kind='stable');return a[i]
class Oval:
    """Elliptic horizontal stations. Two tangent half ellipses set breadth vs height."""
    def __init__(self,rails,half_width,cy,waist_y):
        self.f,self.b=map(rail,rails);self.width=half_width;self.cy=cy;self.waist=waist_y
    def section(self,z):
        py=41-(z-EZ)/SS
        a,b=self.f[0,1],self.f[-1,1]
        s=np.clip(py,a,b)
        x1,x2=wx(np.interp(s,self.f[:,1],self.f[:,0])),wx(np.interp(s,self.b[:,1],self.b[:,0]))
        k=(s-self.waist)/((self.waist-a) if s<self.waist else (b-self.waist))
        ry=max(.08,self.width*np.sqrt(max(0,1-k*k)))
        return (x1+x2)/2,max((x2-x1)/2,.08),ry,abs(py-s)*SS
    def field(self,x,y,z):
        cx,rx,ry,out=self.section(z)
        ux=(x-cx)/rx;uy=(y-self.cy)/ry
        v=(1-np.hypot(ux,uy))*min(rx,ry)
        return v if out==0 else np.minimum(v,-out)
def fair(a,b,r):
    """C2 compact blend of two implicit surfaces; r is the transition span in mm."""
    return np.maximum(a,b)+np.maximum(0,r-np.abs(a-b))**3/(6*r*r)
@lru_cache(maxsize=1)
def ear_rails():
    """Coordinates are (positive Y, Z) or (sagittal half-depth, Z), in mm.
    Tip caps are exact circles. Terminal tangents of the rails match the caps."""
    base=float(wz(31.5)-10.)
    top=float(wz(7.5))
    def towards_cap(root,root_direction,center,r,theta):
        cap=arc(center,r,theta,90)
        pair=biarc(root,root_direction,cap.ends()[0],cap.tangents()[0])
        return [*pair.edges,cap]
    outer=towards_cap([79.,base],[.44,1.],[82.3,top-6.],6.,18.)
    # The measured inner edge at front row 15 is 11.3 source pixels from
    # symmetry. This single station joins root and unchanged circular tip.
    inner_station=[43.,EZ+(39.-15.)*SF]
    inner_tangent=[.60,1.]
    inner=list(biarc([24.,base],[.20,1.],inner_station,inner_tangent).edges)
    inner+=towards_cap(inner_station,inner_tangent,[82.3,top-6.],6.,141.)
    depth=towards_cap([25.,base],[.18,1.],[0.,top-6.6],6.6,26.)
    lower=base-29.
    outer=unpack([biarc([65.,lower],[.33,1],outer[0].ends()[0],outer[0].tangents()[0])])+outer
    inner=unpack([biarc([16.,lower],[.20,1],inner[0].ends()[0],inner[0].tangents()[0])])+inner
    depth=unpack([biarc([17.,lower],[.38,1],depth[0].ends()[0],depth[0].tangents()[0])])+depth
    return dict(ucho_zewnetrzne=outer,ucho_wewnetrzne=inner,ucho_polglebokosc=depth)

@lru_cache(maxsize=1)
def ear_tables():
    return tuple(rail(a) for a in ear_rails().values())

def ear(x,y,z):
    base=float(wz(31.5)-10.);top=float(wz(7.5))
    t=np.clip((z-base)/(top-base),0,1)
    outer,inner,rx=(float(np.interp(z,p[:,1],p[:,0])) for p in ear_tables())
    cy=(outer+inner)/2;ry=max(.03,(outer-inner)/2);rx=max(.03,rx)
    cx=wx(43.5)-np.tan(np.radians(7.))*(np.clip(z,base,top)-base)
    root=np.clip((base-z)/29.,0.,1.);cx-=25.*root*root*(3-2*root)
    u=(abs(y)-cy)/ry
    # The front half-section is a single dished ellipse meeting the rear half
    # tangentially at its rim. C2 at the measured boundary of the concha.
    axial=x-cx-4*(1-t)*u
    area=np.maximum(0,1-((t-.49)/.48)**2-(u/.83)**2)
    dish=1-.83*area**2
    v=np.where(axial<0,axial/(rx*dish),axial/rx)
    d=(1-np.hypot(u,v))*min(rx,ry)
    if z<base-29.:d=np.minimum(d,z-(base-29.))
    if z>top:d=np.minimum(d,top-z)
    return d
