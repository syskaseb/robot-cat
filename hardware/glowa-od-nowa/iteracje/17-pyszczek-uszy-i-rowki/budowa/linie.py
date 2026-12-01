import numpy as np
from scipy.interpolate import CubicSpline
from rzut import axes,register

def spline(p,step):
    a=np.asarray(p,dtype=float);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    return CubicSpline(u,a,bc_type='natural')(np.linspace(0,u[-1],max(3,int(np.ceil(u[-1]/step))+1)))

def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)

def points(kind,s,ctrl):
    if kind=='front':
        uv=spline(ctrl,1.05);uv[:,0]=380+s*(uv[:,0]-380)
        yy=(380-uv[:,0])*260/740;zz=209+(370-uv[:,1])*260/740
        origin=np.column_stack([np.full(len(yy),-350.),yy,zz]);out=np.tile([-1.,0,0],(len(yy),1))
    elif kind=='YZ':
        yz=spline(ctrl,.34);origin=np.c_[np.full(len(yz),-350.),s*yz[:,0],yz[:,1]];out=np.tile([-1.,0,0],(len(yz),1))
    elif kind=='lat':
        az,z=spline(ctrl,.45).T;t=np.radians(az);out=np.c_[-np.cos(t),s*np.sin(t),np.zeros(len(t))]
        origin=np.c_[np.full(len(z),-198.),np.zeros(len(z)),z]+180*out
    elif kind=='skos':
        # The two curves stay together on the pad under the real nose.
        # Keep their relative slopes and lengths from the oblique image.
        rt,up,dir=axes('skos');q=register((1063,444),'skos')
        dv=np.array([498.51,571.84])-q
        uv=np.array([register(p,'skos')+dv for p in spline(ctrl,.67)])
        origin=np.array([-228.,0,209.])+(uv[:,0,None]-380)*rt*260/740+(370-uv[:,1,None])*up*260/740+225*dir
        origin[:,1]*=s;out=np.tile(dir,(len(uv),1));out[:,1]*=s
    else:raise ValueError(kind)
    return origin,out
