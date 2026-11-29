"""Common Cartesian cheek chart in the axial frame of the nose.
Each transverse Hermite span meets the sagittal rail and the orbital margin."""
import numpy as np
from scipy.spatial import ConvexHull
from mesh_core import M
from model import fade
import manifold3d as mf

def closed_sheet(y,z,start,end,active):
    rows,cols=y.shape
    face=np.arange(rows*cols).reshape(rows,cols)
    a,b,c,d=face[:-1,:-1],face[1:,:-1],face[1:,1:],face[:-1,1:]
    cells=active[:-1,:-1]&active[1:,:-1]&active[1:,1:]&active[:-1,1:]
    tris=np.r_[np.stack((a[cells],c[cells],b[cells]),1),np.stack((a[cells],d[cells],c[cells]),1)]
    edges=np.sort(np.r_[tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]],axis=1)
    direct=np.r_[tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]
    _,i,count=np.unique(edges,axis=0,return_counts=True,return_index=True)
    a,b=direct[i[count==1]].T
    n=y.size;wall=np.r_[np.stack((b,a,a+n),1),np.stack((b,a+n,b+n),1)]
    f=np.r_[tris,tris[:,::-1]+n,wall]
    v=np.column_stack((np.r_[start.ravel(),end.ravel()],np.tile(y.ravel(),2),np.tile(z.ravel(),2)))
    m=M(mf.Mesh(v.astype('f'),f.astype('uint32')))
    if m.volume()<0:m=M(mf.Mesh(v.astype('f'),f[:,::-1].copy().astype('uint32')))
    if m.is_empty() or m.status()!=mf.Error.NoError:raise ValueError(m.status())
    return m

def rails(mask):
    """Hermite cross sections between the sagittal nose root and the orbital margin."""
    from scipy.interpolate import PchipInterpolator,CubicHermiteSpline
    from scipy.ndimage import gaussian_filter1d
    heights=np.arange(142,204.01,.20)
    zs=[142,149,155,159,163,166,170,174,178,182,186,190,194,198,204]
    widths=[20,22,29,31,28,24,20,16,14,13,12.5,13,14,17,21]
    span=PchipInterpolator(zs,widths)(heights)
    def first(y,z):
        hits=mask.ray_cast([-340,y,z],[-215,y,z])
        return hits[0].position[0]
    end=[];slope=[]
    for z,y in zip(heights,span):
        def station(a):return .5*(first(a,z)+first(-a,z))
        end.append(station(y));slope.append((station(y+.65)-station(y-.65))/1.3)
    end=gaussian_filter1d(end,1.9/.20)
    slope=gaussian_filter1d(np.clip(slope,0,1.8),1.9/.20)
    center=[]
    lower=CubicHermiteSpline([146.5,152,156.5,160,166.2],
           [first(0,146.5),-299.0,-298.65,-296.7,first(0,166.2)],
           [-.37,-.08,.24,1.,(first(0,166.5)-first(0,165.9))/.6])
    for z in heights:
        center.append(first(0,z) if z<146.5 or z>166.2 else lower(z))
    def chart(y,z):
        w=np.interp(z,heights,span);c=np.interp(z,heights,center)
        side=np.interp(z,heights,end);t=np.minimum(np.abs(y)/w,1.)
        k=np.clip(np.interp(z,heights,slope),0,2.6*np.maximum(side-c,0)/w)
        dx=(side-c)*(3*t*t-2*t*t*t)+w*k*(t*t*t-t*t)
        return c+dx+k*np.maximum(np.abs(y)-w,0)
    return chart,lambda z:np.interp(z,heights,span)

def patch(mask,chart,width):
    from stok import TO_WORLD,perimeter,CENTER,SEAT
    yy=np.arange(-91,92)*.4;zz=143.+np.arange(151)*.4
    y,z=np.meshgrid(yy,zz,indexing='ij');u=abs(y);h=z-CENTER
    x=np.zeros_like(y)
    for i in np.ndindex(y.shape):
        hits=mask.ray_cast([-340,y[i],z[i]],[-215,y[i],z[i]])
        x[i]=hits[0].position[0] if hits else -222.
    _,r,uv=perimeter();p=uv*r[:,None];eq=ConvexHull(p).equations
    gap=np.max(y[:,:,None]*eq[:,0]+h[:,:,None]*eq[:,1]+eq[:,2],axis=2)
    goal=chart(y,z)
    from przemieszczenie import weights
    wet=weights(y,z,x,chart,width)*(1-fade(4.7,8.0,gap))*(1-fade(166.4,170.8,z))
    active=(gap<8.2)&(gap>-2.4)&(z>146.4)&(z<171.)&(weights(y,z,x,chart,width)>.055)
    # A rounded merge into the displaced skin. Outer ends of the addition
    # terminate within material. No cutting of both sides of the orbit.
    blend=.09
    extension=np.maximum(x-goal,0)+np.maximum(blend-np.abs(goal-x),0)**2/(4*blend)
    add=x-wet*extension+.72*(1-wet)
    back=np.maximum(x+1.30,add+2.2)
    back=np.maximum(back,SEAT-.19-18*fade(.5,3.6,gap))
    female=M.hull_points([[a,*v] for a in (-340.,-210.) for v in p*1.025+[0,CENTER]])
    return closed_sheet(y,z,add,back,active)-female
