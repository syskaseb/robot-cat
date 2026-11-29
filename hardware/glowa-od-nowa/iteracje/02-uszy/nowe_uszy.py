"""Paired ear drawing in the neutral assembly, mm. +Z up, -X forward."""
import numpy as np
from functools import lru_cache
from head_profiles import wz, wx, ear as original_ear, ear_tables
from arc_design import line, biarc, arc


def cap_rail(center, radius, slope, straight_z, foot, foot_tangent, side):
    # Each flank is a straight line tangent to the circular tip. A tangent
    # biarc takes the other end of that straight into the buried root.
    unit = np.sqrt(1. + slope**2)
    normal = np.array([side, -side*slope]) / unit
    tangent_point = center + radius * normal
    start = tangent_point + (straight_z - tangent_point[1]) * np.array([slope, 1.])
    straight = line(start, tangent_point)
    angle = np.degrees(np.arctan2(normal[1], normal[0]))
    tip = arc(center, radius, angle, 90.)
    return [*biarc(foot, foot_tangent, start, [slope,1.]).edges, straight, tip]


@lru_cache(maxsize=1)
def drawing():
    top = float(wz(7.5))
    cap = np.array([82.4, top - 6.0])
    outer = cap_rail(cap, 6., -.028, 251., [65.,202.], [.50,1.], 1)
    inner = cap_rail(cap, 6., .91, 266., [13.,202.], [.14,1.], -1)
    depth = cap_rail(np.array([0.,top-6.6]), 6.6, -.35, 254., [14.5,202.], [.36,1.], 1)
    return outer, inner, depth


@lru_cache(maxsize=1)
def tables():
    result = []
    for edges in drawing():
        q = np.vstack([edge.points(401) for edge in edges])
        if np.min(np.diff(q[:,1])) < -1.e-6:
            raise ValueError('Niejednoznaczna poziomica prowadnicy')
        result.append(q)
    return result


@lru_cache(maxsize=1)
def rear_root():
    # Retain the genuine lower skirt, then use one tangent return into the
    # straight back of the pinna. Extending the shallow free-ear depth
    # through the root avoids a second shoulder in the rear elevation.
    base = float(wz(31.5)) - 10.
    top = float(wz(7.5))
    def lower_back(z):
        cap = np.clip((base-z)/29.,0.,1.)
        cx = wx(43.5)-np.tan(np.radians(7.))*(np.clip(z,base,top)-base)-25.*cap**2*(3.-2.*cap)
        return cx + np.interp(z, ear_tables()[2][:,1], ear_tables()[2][:,0])
    start = 209.
    end = 233.
    slope = -20./(top-229.)-.35
    target = -175.8-20.*(end-229.)/(top-229.) + 6.6*np.hypot(1.,.35)-.35*(end-(top-6.6))
    t0 = (lower_back(start+.1)-lower_back(start-.1))/.2
    pair = biarc([lower_back(start),start],[t0,1.],[target,end],[slope,1.])
    return np.vstack([e.points(401) for e in pair.edges])

def ear_field(x,y,z):
    if z <= 209.:
        return original_ear(x,y,z)
    top = float(wz(7.5))
    outer, inner, rx = [float(np.interp(z,q[:,1],q[:,0])) for q in tables()]
    x_axis = -175.8 - 20.*(z-229.)/(top-229.)
    new_axis = x_axis
    phase = np.clip((z-218.)/(top-218.),0.,1.)
    # The lower ring of the assembly covers the moving collar. Loft its last
    # unchanged station into each new ear; the skull behind it is a separate
    # unchanged primitive. Only one oval exists at any intermediate station.
    u0 = np.clip((z-209.)/32.,0.,1.)
    w = u0**3*(10.+u0*(-15.+6.*u0))
    if w < 1.:
        old = [float(np.interp(z,t[:,1],t[:,0])) for t in ear_tables()]
        outer,inner,rx = (np.array(old)*(1.-w) + np.array([outer,inner,rx])*w)
        base = float(wz(31.5))-10.
        old_phase = np.clip((z-base)/(top-base),0.,1.)
        foot = np.clip((base-z)/29.,0.,1.)
        old_x = wx(43.5)-np.tan(np.radians(7.))*(np.clip(z,base,top)-base)-25.*foot**2*(3.-2.*foot)
        x_axis = (1.-w)*old_x + w*x_axis
        phase = (1.-w)*old_phase + w*phase
    ry=max(.03,(outer-inner)/2.); rx=max(.03,rx)
    u=(np.abs(y)-(outer+inner)/2.)/ry
    bowl=np.maximum(0.,1.-((phase-.49)/.48)**2-(u/(.83+.01*w))**2)
    axial=x-x_axis-(4.-w)*(1.-phase)*u
    true_rx = 6.6*np.hypot(1.,.35) - .35*(z - (top-6.6))
    if z < 254.:
        back = rear_root()
        rear = (np.interp(z,back[:,1],back[:,0]) - x_axis) if z < 233. else new_axis + true_rx - x_axis
        front_depth = rx + w*(true_rx-rx)
    else:
        rear = rx
        front_depth = rx
    fore=front_depth*(1.-.20*w)*(1.-.83*bowl**2)
    val=(1.-np.hypot(u,np.where(axial<0.,axial/fore,axial/rear)))*min(ry,rx)
    return np.minimum(val,top-z) if z>top else val
