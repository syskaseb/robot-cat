"""Sculpt one continuous face in the installed camera/ToF coordinate frame."""
from pathlib import Path
from tempfile import gettempdir
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
BASE = HERE.with_name("ola-head")
WORK = Path(gettempdir()) / "robot-cat-ola-portrait"
sys.path.insert(0, str(BASE))

from head_surface import EYES, blend, ellipse, mesh_sdf

# Height, longitudinal and lateral centers, section half-depth and half-width.
# The last stations round the point. The opening turns independently.
EAR_STATIONS = np.array([
    (164.7, -179.2, 68.6, 6.4, 5.0), (172.4, -178.5, 65.5, 9.9, 10.6),
    (180, -177.8, 60.4, 12.1, 16.0),
    (186, -177.2, 56.1, 13.8, 21.0), (190, -177.0, 54.6, 15.3, 23.2),
    (201, -177.4, 54.5, 14.9, 24.4), (212, -177.5, 58.1, 12.8, 20.1),
    (224, -177.8, 62.3, 9.2, 15.5), (234.5, -178.4, 66.9, 6.4, 10.1),
    (240.4, -179.0, 69.3, 4.2, 5.7), (243, -179.3, 70.4, 2.3, 3.2),
    (244.4, -179.5, 71.1, .52, .70),
])
EAR = PchipInterpolator(EAR_STATIONS[:, 0], EAR_STATIONS[:, 1:], axis=0)
MOUTH = PchipInterpolator([0., 11., 20., 29., 38., 49.],
                         [100., 98.0, 97.7, 99.4, 102., 110.])
RANGES = ((-263., -134.), (-93., 93.), (75., 252.))

def smooth(t):
    t = np.clip(t, 0., 1.)
    return t*t*t*(10.+t*(-15.+6.*t))

def difference(a, b, radius):
    return -blend(-a, b, radius)

def ear_parameters(z):
    return np.moveaxis(EAR(np.clip(z, *EAR_STATIONS[[0,-1],0])), -1, 0)

def ear_turn(z):
    return .29*smooth((z-183.)/35.)+.08

def ear_geometry(x, y, z):
    cx, cy, rx, ry = ear_parameters(z)
    u = abs(y)-cy
    # Shear the cross section to steer the opening outward.
    depth_axis = x-cx-ear_turn(z)*u
    ear = (np.hypot(depth_axis/rx, u/ry)-1.)*np.minimum(rx, ry)
    return np.maximum(ear, np.maximum(EAR_STATIONS[0,0]-z, z-EAR_STATIONS[-1,0]))

def ear_well(y, z):
    cx, cy, rx, ry = ear_parameters(z)
    u = abs(y)-cy
    # The rising floor traces the skull at the root of the triangle.
    outer_station=np.maximum(abs(y)-43.,0.)
    root=204.0-.60*outer_station-.0108*outer_station**2
    root+=2.45*smooth((abs(y)-67.5)/8.8)
    root-=2.9*smooth((abs(y)-57.)/15.)
    side = (abs(u)/ry-.84)*np.minimum(ry, 16.)
    outline = -blend(-side, -np.maximum(root-z, (z-242.5)*.88), 3.14)
    front = cx+ear_turn(z)*u-rx*np.sqrt(np.maximum(0., 1.-(u/ry)**2))
    # Blend the three distances through the well instead of using
    # the nearest edge as the floor. This removes the ridge where
    # the side wall hands off to the lower, curved rim.
    wall_clearance=(1.-(u/(.84*ry))**2)*np.minimum(ry,16.)*.52
    side_depth=1.-np.exp(-(np.maximum(0.,wall_clearance)/6.7)**2)
    base_depth=1.-np.exp(-(np.maximum(0.,z-root)/9.9)**2)
    tip_depth=1.-np.exp(-(np.maximum(0.,242.5-z)/5.8)**2)
    depth=np.minimum(12.45,1.4*rx)*side_depth*base_depth*tip_depth
    return outline, front+.88+depth, front

def head_volume(x, y, z):
    u = abs(y)
    anterior = smooth((-x-169.)/55.)
    # One sweep from a rounded frontal dome to the broad lower orbit.
    forehead = 2.4*np.exp(-((u-37.)/51.)**2-((z-179.)/31.)**2)
    cheek = 7.3*np.exp(-((u-45.)/29.)**2-((z-117.)/33.)**2)
    width = 9.+17.*smooth((z-117.)/72.)
    bridge = (6.+5.*np.exp(-((z-127.)/19.)**2))*np.exp(-(u/width)**2-((z-149.)/46.)**2)
    # A raised central frontal mantle fades into two shallow temporal
    # transitions. Its width follows the brow toward the root of each ear.
    mid_width=13.6+.46*np.clip(z-149.,0.,67.)+6.*smooth((z-179.)/29.)
    central_mantle=1.78*(1.-smooth((u-mid_width+8.)/21.))
    central_mantle*=smooth((z-141.)/23.)*(1.-smooth((z-200.)/20.))
    dome = ellipse(x+anterior*(forehead+cheek+bridge+central_mantle), y, z,
                   (-177., 0., 147.3), (58.7, 80.1, 64.))
    jaw = ellipse(x, y, z, (-199., 0., 106.), (40.5, 58., 22.))
    chin = ellipse(x, y, z, (-223.5, 0., 96.9), (23., 34.5, 11.6))
    lower = blend(blend(dome, jaw, 8.8), chin, 6.0)
    for side in (-1., 1.):
        lateral = side*y
        pad = ellipse(x-.23*(lateral-17.), y, z+.06*(lateral-17.),
                      (-234.1, side*18.7, 110.35), (16.9, 19.0, 12.7))
        lower = blend(lower, pad, 4.4)
    saddle = ellipse(x-.31*(z-116.), y, z, (-238.0, 0., 116.0), (9., 11.4, 8.4))
    outer = blend(lower, saddle, 4.7)
    # A shallow line within the swept upper lip, tapering tangentially
    # into the outer end of each pad.
    groove = np.exp(-((z-MOUTH(np.clip(u,0.,49.)))/.94)**2)
    outer += .57*groove*smooth((37.-u)/12.)*smooth((-x-227.)/19.)
    philtrum = ellipse(x, y, z, (-249.7, 0., 107.1), (10., 2.35, 10.0))
    return difference(outer, philtrum, 1.15)

def outline(x, y, z):
    return blend(head_volume(x, y, z), ear_geometry(x, y, z), 5.0)

def opening(x, y, z, f):
    u = np.sign(f[2])*(y-f[2])
    v = z-f[3]
    section = smooth((-x-222.)/11.)
    width = 19.6+7.4*section
    centre = -.6+.075*u
    # The upper arch has more lift than the lower, cheek-side edge.
    height = np.where(v>=centre, 19.4+4.3*section, 18.2+2.45*section)
    cross = (np.hypot(u/width, (v-centre)/height)-1.)*18.5
    return -blend(-cross, -(x+221.4-.13*u), 1.65)

def field_blend(x, y, z, f):
    # Round the transition into the camera's rectangular frustum.
    # This rounded tool always contains the exact clearance pyramid.
    depth = np.maximum(0., f[1]-x)
    dh = (abs(y-f[2])-f[4]-.70-depth*np.tan(np.deg2rad(f[6])))*.8
    dv = (abs(z-f[3])-f[5]-.70-depth*np.tan(np.deg2rad(f[7])))*.8
    rounded = -blend(-dh,-dv,3.0)-.75
    return np.maximum(rounded,x-(f[1]+.21))

def shell(x, y, z):
    rim, floor, lip = ear_well(y, z)
    temple_entry=10.05*smooth((198.-z)/18.)*smooth((abs(y)-53.)/19.)
    front_limit=lip-1.65-temple_entry-x
    pocket=-blend(-rim, -(x-floor), 1.05)
    pocket=-blend(-pocket,-front_limit,2.25)
    face = difference(outline(x, y, z), pocket, .76)
    for eye in EYES:
        face = difference(face, opening(x, y, z, eye), 2.65)
        face = difference(face, field_blend(x,y,z,eye), 2.9)
    # The continuous orbit wall thickens near the dark cup's register.
    thick = 2.86 + 1.6*np.exp(-((abs(y)-40.)/31.)**2-((z-142.)/30.)**2)
    wall = np.maximum(face, -(face+thick))
    wall = np.minimum(wall, np.maximum(face, ear_geometry(x,y,z)-1.3))
    support = ellipse(x, y, z, (-227.0, 0., 112.), (11.3, 14.6, 9.2))
    return np.maximum(np.minimum(wall, support), x+160.)

def nose_field(x, y, z):
    dz = z-113.4
    sloping_sides = abs(y)*.89-.67*dz-5.6
    triangle = -blend(-sloping_sides, -(dz-4.9), 2.7)
    front = -252.1+.047*y*y+.077*(z-114.7)**2
    # Ease the bridge cap just behind the full camera field near its
    # top edge, leaving a curved nose rather than a prism-shaped shave.
    x_cam,y_cam,z_cam=EYES[0][1:4]
    dy=(y_cam-abs(y)-5.05)/np.tan(np.deg2rad(51.))
    dz=(abs(z-z_cam)-5.05)/np.tan(np.deg2rad(33.5))
    clearance=x_cam-np.maximum(dy,dz)+.35
    front=-blend(-front,-clearance,2.1)
    return -blend(-triangle, -np.maximum(front-x, x+244.0), 1.75)

def make_sculpt():
    WORK.mkdir(exist_ok=True)
    mesh_sdf(RANGES, shell, .64).export(WORK/"Cranium-sculpt.stl")
    mesh_sdf(((-263., -113.), *RANGES[1:]), outline, .88).export(WORK/"Cranium-outer.stl")
    mesh_sdf(((-257., -240.), (-14., 14.), (100., 121.)), nose_field, .28).export(WORK/"Nose-sculpt.stl")
    for sign, tag in ((1, "L"), (-1, "R")):
        def inlay(x, y, z):
            border, floor, _ = ear_well(y, z)
            return np.maximum(border+.90, np.maximum(x-floor+.23, floor-1.43-x))
        ears = (23., 89.) if sign>0 else (-89., -23.)
        mesh_sdf(((-219., -152.), ears, (166., 244.2)), inlay, .33).export(WORK/f"Inlay-{tag}.stl")

if __name__ == "__main__":
    make_sculpt()
