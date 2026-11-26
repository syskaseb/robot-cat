"""Articulated nape. Rounded, pitch-carried return above the inner cable arch."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from neck_shroud import closed_grid
from head_checks import poly
import vtk

def ray_surface(mesh):
    loc=vtk.vtkStaticCellLocator()
    loc.SetDataSet(poly(mesh.vertices,mesh.faces))
    loc.BuildLocator()
    return loc,np.zeros(len(mesh.faces),int),{'0':'surface'}

def cap_radius(y):
    # Measured outer radius at the retained pitchback's dorsal surface.
    nodes=[0.,15.,30.,40.,50.,55.,60.,65.,68.,71.,74.,76.]
    radius=[91.8,91.1,88.9,85.7,80.9,77.9,73.7,68.,63.7,58.,49.,39.]
    return float(PchipInterpolator(nodes,radius)(np.clip(abs(y),0.,76.)))

def pitch_eave():
    # Preserve the central cable arch under a smooth exterior continuous
    # with the original back. Its angular overlap remains at -10 pitch.
    nt,ns=107,28
    points=[]
    for inward in (0.,1.):
        for s in np.linspace(0,1,ns):
            for y in np.linspace(-69.,69.,nt):
                v=abs(y)
                end=13.+10.*np.exp(-(v/40.)**2)
                alpha=np.deg2rad(4.+s*(end-4.))
                r=cap_radius(y)-.75+2.10*np.sin(.5*np.pi*s)-inward*2.35
                points.append((-159.+r*np.sin(alpha),y,121.+r*np.cos(alpha)))
    shell=closed_grid(points,nt,ns)
    # Twin radial returns behind the eave shield the side view of the
    # CSI arch. Both are part of the pitching print and stop outside the
    # full radius of the yaw arch, even with relative pitch rotation.
    for side in (-1.,1.):
        wall=[]
        ny,na=25,32
        for inward in (0.,1.):
            for t in np.linspace(0.,1.,na):
                for u in np.linspace(0.,1.,ny):
                    y=(20. if side>0. else -35.)+15.*u
                    v=abs(y)
                    blend=np.sin(np.pi*u)**.7
                    end=19.5+7.3*blend
                    angle=np.deg2rad(7.+t*(end-7.))
                    base=cap_radius(y)-.7+1.95*np.sin(.5*np.pi*t)
                    safe=np.interp(v,[15.,30.,40.],[83.7,81.,77.])+1.9
                    roll=np.clip((t-.71)/.29,0.,1.)
                    roll=roll*roll*(3.-2.*roll)
                    outer=base-(base-safe-1.45)*roll
                    thickness=(outer-safe)*(.30+.70*blend)
                    r=outer-inward*thickness
                    wall.append((-159.+r*np.sin(angle),y,121.+r*np.cos(angle)))
        patch=closed_grid(wall,ny,na)
        shell+=patch
    return shell
