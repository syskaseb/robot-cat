"""Transverse reparameterisation of the two complete cheek lobes.
X and Z are invariant along each machining section; the derivative in
Y is in [0.76,1]. Consequently the finite-thickness map is one-to-one
even across the lower cheek and the side beneath the eye.
"""
import numpy as np
from pathlib import Path
from luki import ease
from siodlo import foundation
import podzial
def corrected(v):
    q=foundation(v);x,y,z=q.T;s=np.abs(y)
    # Behind the real plug the open key must travel sideways by 16 mm.
    # Measure distance from the entire swept land, including its little handle.
    deep=ease((x+295.)/22.)
    land=4.+(8.9+15.2*deep)*ease((z-142.)/13.)
    t=np.clip((s-land)/8.,0.,1.)
    reach=8.*(t**3-.5*t**4)+np.maximum(s-land-8.,0.)
    # One straight section through both skins. The full temple section returns
    # to the fixed split behind it, and below the bowl of each optical carrier.
    top=189.-20.*ease((x+298.)/38.)
    strength=.24*ease((top-z)/34.)*ease((z-111.)/26.)*ease((-224.-x)/48.)
    q[:,1]=y-np.sign(y)*strength*reach
    return q
