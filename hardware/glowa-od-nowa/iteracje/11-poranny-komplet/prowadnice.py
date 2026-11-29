"""Oblique sections of the two pad bellies and common chin, in millimetres.
Each row is one transverse section. XZ axes and origin are defined in poduszki.py.
The last two outboard rails use the measured original cheek at Y=36 and Y=42 mm. Symmetry gives an exactly horizontal tangent at the midplane.
"""
import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
T=np.array([-26.,-18.,-10.,-4.,2.,8.,14.,20.,26.])
Y=np.array([0.,6.,12.,18.,24.,30.])
SECTIONS=np.array([
    [-6.6,-8.,-13.2,-19.5,-24.3,-29.6],
    [ .0,-1.1,-4.8,-12.2,-18.2,-22.0],
    [ 1.9, .8,-2.6, -9.2,-12.4,-13.2],
    [ 1.6, .4,-5.0,-5.6, -5.6, -8.2],
    [  .8, .3,-1.9, 2.6,  2.2, -3.8],
    [ 2.6,5.7, 8.6, 7.6,  4.4, -1.1],
    [ 4.5,8.3,10.2, 8.3,  4.9,  -.6],
    [ 3.5,6.4, 7.4, 6.0,  3.5, -2.0],
    [ 1.3,2.0, 2.9, 2.3,  -.5, -5.5]])
def panel(chart):
    ys=np.r_[Y,36,42];rows=np.column_stack([SECTIONS,chart(T,[36.,42.])])
    both=np.r_[-ys[:0:-1],ys]
    spline=RectBivariateSpline(T,both,np.column_stack([rows[:,:0:-1],rows]))
    ts=np.linspace(-26,26,105);across=np.linspace(-42,42,169)
    # Fair the control net over 2.15 mm, keeping a single turn at the crown of each pad.
    grid=gaussian_filter(spline(ts,across),sigma=(4.3,4.3),mode='nearest')
    return RectBivariateSpline(ts,across,grid)
