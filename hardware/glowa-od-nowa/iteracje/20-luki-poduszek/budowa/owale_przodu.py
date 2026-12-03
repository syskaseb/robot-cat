"""Paired oval whisker pads. Dimensions are in neutral assembled millimetres.

The lower hemisphere is set by an elliptical latitude in the frontal plane
and a smoothly convex longitudinal section. Each oval has its own centre.
The pre-existing cut follows the same material as the two sides of the wall.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from luki import ease
from szerokosc import corrected as cheeks

# Lower latitude of the existing pad in J. Values follow the transferred,
# machined perimeter; only the lower branch through the two cheeks is used.
S = [0,1.2,5.3,9.8,15.9,19.8,24.4,28.7,31.8,35.7,37.7,38.8,42,49]
Z = [143.7,142.3,141.1,140.6,140.4,140.8,141.7,143.4,145.2,147.2,148.5,150.9,154.,157.]
old_latitude=PchipInterpolator(S,Z)

def corrected(v):
    q=cheeks(v)
    x,y,z=q.T
    s=np.abs(y)
    # Front eye span projects to about 77 mm in this view. The complete
    # ellipse's lower pole is 19.3 mm off centre and 137.75 mm above datum.
    # A narrow, filleted junction separates the actual two lobes.
    station=np.sqrt(s*s+.35**2)-.35
    u=(station-19.3)/20.65
    latitude=150.8-13.05*np.sqrt(np.maximum(.085,1.-u*u))
    # Continue the rising outside flank on the unbroken lateral cheek.
    edge=np.clip(s,0.,49.)
    offset=latitude-old_latitude(edge)
    # From the last reliable outside station continue the tangent into the
    # cheek, with a cubic Hermite return to the existing shell at 44.5 mm.
    start,end=37.5,44.5
    u0=(np.sqrt(start**2+.35**2)-.35-19.3)/20.65
    d0=150.8-13.05*np.sqrt(1.-u0*u0)-old_latitude(start)
    slope=13.05*u0/np.sqrt(1.-u0*u0)/20.65*start/np.hypot(start,.35)-old_latitude.derivative()(start)
    t=np.clip((s-start)/(end-start),0.,1.)
    continuation=(1.+2.*t)*(1.-t)**2*d0+t*(1.-t)**2*(end-start)*slope
    offset=np.where(s<start,offset,continuation)
    # Give the lower half of each physical pad a convex axial section,
    # meeting its round tip tangentially. The outside width and nose seat
    # are anchored. This changes the section through material on both sides.
    oval_r2=((s-19.3)/20.65)**2+((z-142.)/12.1)**2
    belly=np.maximum(0.,1.-oval_r2)**2
    front=ease((-235.-x)/50.)
    band=ease((z-120.)/16.)*ease((155.25-z)/9.)
    return np.column_stack((x-1.6*belly*front,y,z+band*front*offset))
