"""Coupled anterior mask, backed triangular socket and removable nose. Coordinates
are millimetres in the nose insertion frame."""
from pathlib import Path
import sys
import numpy as np
import manifold3d as mf
from scipy.spatial import ConvexHull
from mesh_core import M,readmesh,export,box
from head_parts import nose_yz,wx,NOSE_DX
from pysk import rigid,R
from model import fade

CENTER=157.
SEAT=wx(7.965)+NOSE_DX+13.6
OFFSET=rigid(np.zeros((1,3)))[0]
TO_LOCAL=np.c_[R.T,-R.T@OFFSET]
TO_WORLD=np.c_[R,OFFSET]

def perimeter():
    points=nose_yz()-[0,CENTER]
    hull=ConvexHull(points)
    corners=points[hull.vertices]
    theta=np.unique(np.round(np.r_[np.arange(0,2*np.pi,np.pi/144),np.mod(np.arctan2(corners[:,1],corners[:,0]),2*np.pi)],8))
    theta=theta[np.r_[True,np.diff(theta)>.00001]]
    if theta[0]+2*np.pi-theta[-1]<.00001:theta=theta[:-1]
    uv=np.stack([np.cos(theta),np.sin(theta)],axis=1)
    dist=1/np.max(uv@(hull.equations[:,:2].T/-hull.equations[:,2]),axis=1)
    p=uv*dist[:,None]
    p[:,1]-=.012*p[:,0]**2*fade(3.1,6.6,p[:,1])
    hull=ConvexHull(p)
    dist=1/np.max(uv@(hull.equations[:,:2].T/-hull.equations[:,2]),axis=1)
    return theta,dist,uv

def solid(loops):
    """Join concentric cyclic sections, closing the last to the first."""
    v=np.concatenate(loops)
    rows,cols=len(loops),len(loops[0])
    i=np.arange(len(v)).reshape(rows,cols)
    j=np.roll(i,-1,axis=1);k=np.roll(i,-1,axis=0);l=np.roll(k,-1,axis=1)
    f=np.concatenate([np.stack([i,j,l],axis=-1).reshape(-1,3),np.stack([i,l,k],axis=-1).reshape(-1,3)])
    s=M(mf.Mesh(v.astype('f'),f.astype('uint32')))
    if s.volume()<0:s=M(mf.Mesh(v.astype('f'),f[:,::-1].copy().astype('uint32')))
    if s.is_empty() or s.status()!=mf.Error.NoError:raise ValueError(s.status())
    return s

def ring(x,yz):
    return np.column_stack((np.broadcast_to(x,len(yz)),yz[:,0],yz[:,1]+CENTER))

def closed_cap(loops,first,last):
    """One triangular fan at each pole, with ruled strips between the sections."""
    n=len(loops[0]);v=np.vstack([*loops,first,last])
    grid=np.arange(len(loops)*n).reshape(-1,n)
    a=grid[:-1];b=np.roll(a,-1,axis=1);c=grid[1:];d=np.roll(c,-1,axis=1)
    top=grid[0];end=grid[-1]
    f=np.vstack([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,c],-1).reshape(-1,3),
        np.stack([np.roll(top,-1),top,np.full(n,len(v)-2)],-1),
        np.stack([end,np.roll(end,-1),np.full(n,len(v)-1)],-1)])
    s=M(mf.Mesh(v.astype('f'),f.astype('uint32')))
    if s.volume()<0:s=M(mf.Mesh(v.astype('f'),f[:,::-1].copy().astype('uint32')))
    if s.is_empty() or s.status()!=mf.Error.NoError:raise ValueError(s.status())
    return s

def back_x(chart,p):
    rise=chart(p[:,0],CENTER+p[:,1])+2.2-SEAT
    return SEAT+np.where(rise>0,rise,0)+np.maximum(.42-abs(rise),0)**2/1.68

def female(chart,uv,r):
    yz=uv*r[:,None]
    loops=[ring(-337.,yz*1.025)]
    for s in np.linspace(1.,.025,30):
        p=yz*s
        back=back_x(chart,p)
        axial_play=.14+.66*fade(.01,1.3,back-SEAT)
        loops.append(ring(back+axial_play,p*1.025))
    return closed_cap(loops,[-337.,0,CENTER],[SEAT+.14,0,CENTER])


def nose(original,uv,r,chart):

    yz=uv*r[:,None];center=-302.0+.050*.05**2
    # Raised corners of two blind, slanted teardrop nostrils in the material.
    loops=[]
    for a in np.linspace(.008,np.pi/2,72):
        scale=np.sin(a);p=yz*scale;y,z=p.T
        across=np.abs(y)-5.95;h=z-1.30-.26*across
        radius=(across/2.95)**2+(h/(1.68-.20*np.tanh(across)))**2
        recess=4.55*np.maximum(1-radius/2.6,0)**3
        skin=chart(y,CENTER+z)
        dome=-302.0+.021*y*y+.050*(z-.05)**2
        crown=dome+(skin-.45-dome)*(1-np.cos(a))**2+recess
        loops.append(ring(crown,p))
    for scale in np.linspace(1.,.025,30):
        p=yz*scale
        loops.append(ring(back_x(chart,p),p))
    face=closed_cap(loops,[center,0,CENTER],[SEAT,0,CENTER])
    rear=original^box([SEAT-.025,-6.,CENTER-4],[SEAT+40,6.,CENTER+4])
    return face+rear

def build(base,out):
    out.mkdir(parents=True,exist_ok=True)
    _,r,uv=perimeter()
    mask=readmesh(base/'Maska.npz');plug=readmesh(base/'Nos.npz').transform(TO_LOCAL)
    from panel import patch,rails
    local=mask.transform(TO_LOCAL)
    chart,width=rails(local)
    from przemieszczenie import deform
    body=deform(base,local,chart,width)
    fill=patch(body.transform(TO_LOCAL),chart,width)
    from wejscie import inlet
    rebuilt=(body+fill.transform(TO_WORLD))-(inlet(chart)+female(chart,uv,r)).transform(TO_WORLD)
    shells=rebuilt.decompose()
    shells.sort(key=lambda s:s.volume(),reverse=True)
    if any(s.volume()>0.001 for s in shells[1:]):raise ValueError([s.volume() for s in shells])
    export(shells[0].as_original().set_tolerance(.0003).simplify(.0006),out/'Maska.stl');export(nose(plug,uv,r,chart).transform(TO_WORLD),out/'Nos.stl')
    from dokladnosc import regularize
    regularize(out/'Maska.stl')
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
