"""Rounded lead-in ahead of the unchanged keyed shoulder and its lateral pin."""
import numpy as np
from stok import perimeter,ring,solid,CENTER

def inlet(chart):
    _,r,uv=perimeter()
    seat=uv*r[:,None]*1.025
    y,z=seat.T
    x=chart(y,CENTER+z)
    # 0.36 mm radial relief tapers over 1.30 mm axial travel, then becomes cylindrical.
    sec=[ring(-336.,seat+uv*.36)]
    for s in np.linspace(0,1,13):
        sec.append(ring(x-.33+1.30*s,seat+uv*.36*(1-s)**2))
    sec.extend([ring(x+.98,seat*.70),ring(-336.,seat*.70)])
    return solid(sec)
