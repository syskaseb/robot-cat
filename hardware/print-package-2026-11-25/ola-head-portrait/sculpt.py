"""Sculpt one continuous face in the installed camera/ToF coordinate frame."""
from os import environ
from pathlib import Path
from tempfile import gettempdir
from functools import partial
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.with_name("ola-head")
WORK = Path(gettempdir()) / environ.get("OLA_PORTRAIT_WORK","robot-cat-ola-portrait")
sys.path.insert(0, str(BASE))

from head_surface import EYES, blend, ellipse, mesh_sdf

# Three long, outward-convex quadratic arcs in the lateral/vertical
# plane. Ordered from the inner foot, around the outer foot and tip.
EAR_CORNERS=np.asarray(((26.0,205.1),(80.7,173.6),(68.4,242.3)))
EAR_CONTROLS=np.asarray(((59.2,184.0),(91.9,224.8),(41.1,238.7)))
EAR_RAKE=.130
for control in (EAR_CORNERS,EAR_CONTROLS):
    control[:,0]+=EAR_RAKE*(control[:,1]-205.)
EAR_RIM=2.55
RANGES = ((-263., -134.), (-93., 93.), (75., 252.))

def smooth(t):
    t = np.clip(t, 0., 1.)
    return t*t*t*(10.+t*(-15.+6.*t))

def difference(a, b, radius):
    return -blend(-a, b, radius)

def arc_points(a,b,c,t):
    return (1.-t)**2*a+2.*t*(1.-t)*b+t*t*c

def arc_tangent(a,b,c,t):
    return 2.*((1.-t)*(b-a)+t*(c-b))

def rounded_ear_arcs():
    """Trim the three long arcs and join their tangent directions."""
    corner_trim=(.034,.036,.067)
    ends=np.roll(EAR_CORNERS,-1,axis=0)
    arcs=list(zip(EAR_CORNERS,EAR_CONTROLS,ends))
    result=[]
    for i,(a,b,c) in enumerate(arcs):
        following=(i+1)%3
        beg,end=corner_trim[i],1.-corner_trim[following]
        t=np.linspace(beg,end,23)[:,None]
        long=arc_points(a,b,c,t)
        n=arcs[following]
        start=arc_points(*n,corner_trim[following])
        outgoing=arc_tangent(a,b,c,end)
        incoming=arc_tangent(*n,corner_trim[following])
        distances=np.linalg.solve(np.column_stack((outgoing,incoming)),start-long[-1])
        control=long[-1]+distances[0]*outgoing
        fillet=arc_points(long[-1], control, start, np.linspace(0.,1.,9)[:,None])
        result.append(np.vstack((long,fillet[1:])))
    return tuple(result)

EAR_ARCS=rounded_ear_arcs()

def ear_profile(y,z):
    # The same signed polygon offset describes the outer rim, opening
    # and liner. Rounded corners are offsets of the same three arcs.
    lateral,height=np.broadcast_arrays(np.abs(y),z)
    inside=np.ones(lateral.shape,dtype=bool)
    walls=[]
    for points in EAR_ARCS:
        nearest=np.full(lateral.shape,np.inf)
        for u,v in zip(points,points[1:]):
            segment=v-u
            dy,dz=lateral-u[0],height-u[1]
            within=np.clip((dy*segment[0]+dz*segment[1])/(segment@segment),0.,1.)
            nearest=np.minimum(nearest,(dy-within*segment[0])**2+(dz-within*segment[1])**2)
            inside &= segment[0]*dz-segment[1]*dy>=-1e-5
        walls.append(np.sqrt(nearest))
    nearest=np.minimum.reduce(walls)
    profile=np.where(inside,-nearest,nearest)
    # Uniform orientation of the aperture. Only the thickness rounds
    # into the temple; the outline and inset do not twist with height.
    lip=-188.1+.224*(lateral-61.)+.077*(height-209.)
    soft=(sum((w+1.25)**-4 for w in walls))**(-.25)-1.12
    inner_depth=8.7*smooth(np.maximum(0.,soft)/10.9)
    inner_depth*=smooth((.05-profile)/4.2)
    well_floor=lip+.66+inner_depth
    # The back carries the rim into the crown on one tapered wedge.
    # This supplies the dark exterior flank of the farther ear in 3/4
    # without rotating the aperture or bending either long edge.
    root_wedge=15.8*np.clip((241.-height)/34.,0.,1.)*np.clip((77.-lateral)/25.,0.,1.)
    rear=lip+3.0+inner_depth+2.2*smooth((230.-height)/24.)+4.1*smooth((203.-height)/23.)+root_wedge
    return profile,lip,well_floor,rear

def ear_geometry(x,y,z,section=None):
    profile,lip,_,rear=ear_profile(y,z) if section is None else section
    rounded_front=lip-.89+.93*smooth(profile/EAR_RIM)
    bevel=-blend(-(rounded_front-x),-(x-rear),1.68)
    return -blend(-(profile-EAR_RIM),-bevel,1.63)

def ear_well(y,z):
    profile,lip,floor,_=ear_profile(y,z)
    return profile-.18,floor,lip

def head_volume(x, y, z, *, rounded_muzzle=False, soft_inner_brow=False,
                lower_profile=None, bridge_profile=None, molded_panels=True):
    u = abs(y)
    anterior = smooth((-x-169.)/55.)
    # One sweep from a rounded frontal dome to the broad lower orbit.
    forehead = 2.4*np.exp(-((u-37.)/51.)**2-((z-179.)/31.)**2)
    cheek = 7.9*np.exp(-((u-43.)/31.)**2-((z-119.)/34.)**2)
    if rounded_muzzle:
        cheek += 2.05*np.exp(-((u-43.)/17.3)**2-((z-(114.+.115*(u-39.)))/10.5)**2)
    width = 9.+17.*smooth((z-117.)/72.)
    bridge = (6.+5.*np.exp(-((z-127.)/19.)**2))*np.exp(-(u/width)**2-((z-149.)/46.)**2)
    # A raised central frontal mantle fades into two shallow temporal
    # transitions. Its width follows the brow toward the root of each ear.
    mid_width=13.6+.46*np.clip(z-149.,0.,67.)+6.*smooth((z-179.)/29.)
    central_mantle=1.38*(1.-smooth((u-mid_width+8.)/21.))
    central_mantle*=smooth((z-141.)/23.)*(1.-smooth((z-200.)/20.))
    # These shallow rounded channels describe two continuous frontal
    # panels rather than separate ribs. The lateral seam approaches
    # the upper cheek with the same restrained scale.
    rise=np.maximum(0.,z-145.)
    forehead_line=16.8+.128*rise+.00042*rise**2
    panel_transition=.80*np.exp(-((u-forehead_line)/1.40)**2)
    panel_transition*=smooth((z-143.)/8.)*(1.-smooth((z-205.)/9.))
    if soft_inner_brow:
        panel_transition *= smooth((z - 159.) / 18.)
    cheek_line=153.4+.46*(u-59.)+.004*(u-59.)**2
    temple_transition=.64*np.exp(-((z-cheek_line)/1.39)**2)
    temple_transition*=smooth((u-55.)/6.)*smooth((86.-u)/7.)
    if not molded_panels:
        panel_transition = temple_transition = 0.
    crown_lift=6.9*np.exp(-((x+187.)/22.)**2-(u/55.)**2)*smooth((z-171.)/34.)
    crown_lift*=smooth((-x-170.)/10.)
    dome = ellipse(x+anterior*(forehead+cheek+bridge+central_mantle-panel_transition-temple_transition), y, z-crown_lift,
                   (-177., 0., 147.3), (58.7, 80.1, 64.))
    jaw = ellipse(x, y, z, (-199., 0., 106.), (40.5, 58., 22.))
    if lower_profile is not None:
        lower = lower_profile(dome, jaw, x, y, z)
    elif rounded_muzzle:
        # Recess a shared rounded chin while the two shorter pads turn
        # back into it on their own lower arcs.
        chin = ellipse(x, y, z, (-213.8, 0., 95.4), (22.5, 34.9, 13.4))
        lower = blend(blend(dome, jaw, 8.8), chin, 8.2)
        pads = [
            ellipse(x-.082*(side*y-21.)+.130*(z-104.0), y+.090*side*(z-104.0), z,
                    (-231.95,side*22.05,103.65), (15.55,22.35,16.75))
            for side in (-1.,1.)
        ]
        lower = blend(lower, blend(pads[0],pads[1],.95), 2.75)
    else:
        chin = ellipse(x, y, z, (-221.1, 0., 95.3), (22.7, 33.1, 11.2))
        lower = blend(blend(dome, jaw, 8.8), chin, 6.0)
        pads = [
            ellipse(x-.105*(side*y-21.), y, z,
                    (-232.5,side*21.65,104.3), (16.35,22.2,16.4))
            for side in (-1.,1.)
        ]
        lower = blend(lower, blend(pads[0],pads[1],.82), 3.8)
    # Convex sections share one slope down the centerline. The bridge
    # withdraws fully inside the forehead and nose saddle at its ends.
    if bridge_profile is None:
        descent=np.clip((z-118.)/48.,0.,1.)
        bridge_front=-247.64+7.75*descent+.80*descent**2
        bridge_front+=4.7*(1.-smooth((z-110.)/10.))
        bridge_front+=15.0*(1.-smooth((z-103.)/12.5))
        bridge_front+=17.0*smooth((z-152.)/25.)
        bridge_front+=.62*np.exp(-((z-120.)/4.1)**2)
        bridge_width=11.5+7.4*smooth((z-132.)/38.)
        bridge_width+=2.65*np.exp(-((z-133.)/17.)**2)
        bridge_radius=15.5
        cross=(np.hypot((x-bridge_front-bridge_radius)/bridge_radius,y/bridge_width)-1.)*12.
        bridge_body=-blend(-cross,-np.maximum((110.-z)*.82,(z-176.)*.75),3.4)
    else:
        bridge_body=bridge_profile(x,y,z)
    lower_blend=2.9+1.65*np.exp(-((z-139.)/26.)**2)
    outer=blend(lower,bridge_body,lower_blend)
    seam=ellipse(x,y,z,(-246.9,0.,104.9),(9.9,1.44,5.85))
    return difference(outer,seam,.96)


def ear_root_radius(z):
    return 4.7+2.25*smooth((200.-z)/19.)

def outline(x, y, z, *, face_volume=head_volume, ear_sections=ear_profile):
    ear = ear_geometry(x, y, z, ear_sections(y, z))
    return blend(face_volume(x, y, z), ear, ear_root_radius(z))

def opening(x, y, z, f):
    u = np.sign(f[2])*(y-f[2])
    v = z-f[3]
    section = smooth((-x-222.)/11.)
    width = 19.6+7.4*section
    centre = .55+.033*u
    # The upper arch has more lift than the lower, cheek-side edge.
    height = np.where(v>=centre, 19.0+5.2*section, 17.6+2.4*section)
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

def shell(x, y, z, *, face_volume=head_volume, soft_inner_brow=False,
          ear_sections=ear_profile, ear_well_profile=None):
    section=ear_sections(y,z)
    contour,lip,floor,_=section
    if ear_well_profile is not None:
        contour=ear_well_profile(contour,y,z)
    temple_entry=2.45+3.5*smooth((200.-z)/21.)*smooth((abs(y)-55.)/18.)
    passage=-blend(-(contour-.18),floor-x,1.35)
    pocket=-blend(-passage,-(lip-temple_entry-x),1.5)
    # Continue the inside of the pocket toward the front. The lower
    # temple may round around it but must leave room for the solid liner
    # to enter along the same axis at every point within the rim.
    insertion=-blend(-(contour+.10),floor-x,.70)
    pocket=np.minimum(pocket,insertion)
    ear=ear_geometry(x,y,z,section)
    face=difference(blend(face_volume(x,y,z),ear,ear_root_radius(z)),pocket,.76)
    for eye in EYES:
        socket = opening(x, y, z, eye)
        field = field_blend(x, y, z, eye)
        standard = difference(difference(face, socket, 3.32), field, 2.9)
        if soft_inner_brow:
            # Join both tools into one broad fillet at the inner upper
            # orbit. The separate assembly trims still define the seat.
            u = abs(y)
            change = smooth((z - 148.) / 11.) * (1. - smooth((z - 171.) / 14.))
            change = change * smooth((u - 4.5) / 8.) * (1. - smooth((u - 24.) / 10.))
            change = change * smooth((-x - 218.) / 12.)
            broad = difference(face, blend(socket, field, 4.4), 6.65)
            standard = standard + change * (broad - standard)
        face = standard
    # The continuous orbit wall thickens near the dark cup's register.
    thick = 2.86 + 1.6*np.exp(-((abs(y)-40.)/31.)**2-((z-142.)/30.)**2)
    wall = np.maximum(face, -(face+thick))
    wall = np.minimum(wall, np.maximum(face, ear-1.15))
    nose_register=ellipse(x,y,z,(-227.0,0.,112.),(11.3,14.6,9.2))
    # A low saddle joins the inner cheeks behind the removable nose.
    # Its shoulders overlap the nose pocket in profile and are trimmed
    # with the original sensor fields and the front insertion tool.
    nose_saddle=ellipse(x,y,z,(-239.85,0.,117.6),(7.55,19.0,5.5))
    nose_support=blend(nose_register,nose_saddle,2.65)
    return np.maximum(blend(wall,nose_support,1.65),x+160.)

def nose_field(x,y,z):
    # A single rounded panel with broad shoulders and a short taper.
    top_blend=1.22*np.exp(-(y/5.2)**2)*smooth((z-117.5)/2.5)
    latitude=(z+top_blend-114.18)/7.55
    width=9.83+4.0*np.tanh(2.1*latitude)
    triangle=(np.power(np.power(np.abs(latitude),2.5)+np.power(np.abs(y)/width,2.5),.4)-1.)*7.55
    front=-250.4+.019*y*y+.071*(z-114.8)**2
    # Ease the bridge cap just behind the full camera field near its
    # top edge, leaving a curved nose rather than a prism-shaped shave.
    x_cam,y_cam,z_cam=EYES[0][1:4]
    dy=(y_cam-abs(y)-5.05)/np.tan(np.deg2rad(51.))
    dz=(abs(z-z_cam)-5.05)/np.tan(np.deg2rad(33.5))
    clearance=x_cam-np.maximum(dy,dz)+.35
    front=-blend(-front,-clearance,2.1)
    return -blend(-triangle, -np.maximum(front-x, x+244.0), 1.75)

def make_mask_fields(face_volume=head_volume, *, soft_inner_brow=False):
    WORK.mkdir(exist_ok=True)
    surface = partial(shell, face_volume=face_volume, soft_inner_brow=soft_inner_brow)
    mesh_sdf(RANGES, surface, .64).export(WORK/"Cranium-sculpt.stl")
    mesh_sdf(((-263., -113.), *RANGES[1:]), partial(outline,face_volume=face_volume), .88).export(WORK/"Cranium-outer.stl")

def make_sculpt():
    make_mask_fields()
    mesh_sdf(((-257., -240.), (-16., 16.), (104., 126.)), nose_field, .28).export(WORK/"Nose-sculpt.stl")
    for sign, tag in ((1, "L"), (-1, "R")):
        def inlay(x, y, z):
            border, floor, _ = ear_well(y, z)
            return np.maximum(border+.63, np.maximum(x-floor+.23, floor-1.43-x))
        ears = (23., 93.) if sign>0 else (-93., -23.)
        mesh_sdf(((-219., -152.), ears, (159., 248.8)), inlay, .33).export(WORK/f"Inlay-{tag}.stl")

if __name__ == "__main__":
    make_sculpt()
