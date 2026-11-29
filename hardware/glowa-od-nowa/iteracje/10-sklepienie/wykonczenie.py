"""Paint boundary follows the concavity formed by I2's oval transverse ear sections."""
import numpy as np
from nowe_uszy import tables
from head_profiles import wz
WARM=np.array([77,64,51],dtype=np.uint8)

def level(v):
    x,y,z=np.asarray(v).T
    tab=tables()
    outer,inner=[np.interp(z,a[:,1],a[:,0]) for a in tab[:2]]
    u=(np.abs(y)-.5*(outer+inner))/np.maximum(.5*(outer-inner),.2)
    phase=(z-218.)/(float(wz(7.5))-218.)
    # Isoline of the existing bowl, shortened at the buried heel and around the free rim.
    ellipse=1.-((phase-.58)/.326)**2-((u+.02)/.734)**2
    cx=-175.8-20.*(z-229.)/(float(wz(7.5))-229.)
    return np.minimum(ellipse,(cx-x-1.)/3.)

def colours(v,f,graphite):
    v=np.asarray(v);f=np.asarray(f)
    tri=v[f];p=tri.mean(1)
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    keep=(level(p)>0)&(n[:,0]<0)
    result=np.tile(np.asarray(graphite,dtype='uint8'),(len(f),1))
    result[keep]=WARM
    return result
