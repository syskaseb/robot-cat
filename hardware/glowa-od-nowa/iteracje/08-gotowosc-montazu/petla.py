"""Four constant-length jacket paths between the true existing moving and fixed ends.
A 36-mm tangent elbow leads into the longitudinal U. The four existing stock
lengths are taken up by the lengths of the two straight legs and the rolling bend.
"""
from pathlib import Path
import hashlib,subprocess,json
import numpy as np
from scipy.optimize import brentq
def length(points):
    return np.linalg.norm(np.diff(points,axis=0),axis=1).sum()
def source(pkg):
    relative='hardware/cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day19-whole-appearance-and-moving-neck-correction/bus-return.json'
    root=pkg.parents[1];path=root/relative
    data=path.read_bytes() if path.is_file() else subprocess.check_output(['git','-C',str(root),'cat-file','blob','HEAD:'+relative])
    if hashlib.sha256(data).hexdigest()!='921bcb78983cc4e70ad95421391c097117827fb019dd3fb5706505a4558e9fa3':raise ValueError('Nieznane osie EXT011–014')
    return json.loads(data)
from neck_fit import joint
import math
X,Y,Z=np.eye(3)
def unit(v):return v/np.linalg.norm(v)
def arc(p,t,n,r,angle):
 a=np.linspace(0,angle,1+max(4,math.ceil(55*abs(angle))))
 return p+r*(np.sin(a)[:,None]*t+(1-np.cos(a))[:,None]*n)
def line(a,b):return np.linspace(a,b,max(2,1+math.ceil(np.linalg.norm(b-a)/1.3)))
def join(*paths):return np.vstack([paths[0],*[p[1:] for p in paths[1:]]])
def paths(yaw,pitch,camber):
 R,T=joint(yaw,pitch);start=R@[-151.,-40.,161.]+T;end=np.array([-57.,49.,138.])
 u=R@X;t=X;ang=math.acos(np.clip(u@t,-1,1))
 pre=arc(start,u,unit(t-u*(t@u)),36,ang) if ang>1e-7 else np.array([start])
 d=end-pre[-1];v=d-t*(d@t);r=np.linalg.norm(v)/2
 a=(248-36*ang-np.pi*r+d@t)/2;b=a-d@t
 circ=arc(pre[-1]+a*t,t,unit(v),r,np.pi)
 path=join(pre,line(pre[-1],circ[0]),circ,line(circ[-1],end))
 tang=np.array([unit(x)for x in np.gradient(path,axis=0)])
 ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];alpha=ss/ss[-1]
 vx=R@Y;axes=[]
 for u in tang:
  vx=unit(vx-u*(vx@u));axes.append(vx.copy())
 axes=np.array(axes);roll=np.arctan2(np.cross(axes[-1],-Y)@tang[-1],axes[-1]@(-Y))*alpha
 side=axes*np.cos(roll[:,None])+np.cross(tang,axes)*np.sin(roll[:,None])
 res=[]
 for i,(dy,dz) in enumerate([(-1.2,-1.2),(1.2,-1.2),(-1.2,1.2),(1.2,1.2)]):
  p=np.round(path+dy*side+dz*np.cross(tang,side),5)
  s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];w=np.minimum(1,np.minimum(s/max(1,a),(s[-1]-s)/max(1,b)))
  q=p.copy();q[:,2]+=camber*max(0,yaw/20)*np.sin(np.pi*s/s[-1])**2
  def fit(dx):return q+np.outer(w*dx,X)
  L=[258.5,251.5,258.5,251.5][i]
  shift=brentq(lambda x:length(fit(x))-L,-12,20);res.append(fit(shift))
 return res
