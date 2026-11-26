"""Shape the complete printable Ola head in its mounted millimetre frame."""
import manifold3d as mf
import numpy as np
from scipy.interpolate import PchipInterpolator

import sculpt
from assemble_head import cleaned_shell
from head_surface import EYES, blend, ellipse, mesh_sdf, optic_manifold, to_mf

S = sculpt.smooth
RANGES = (sculpt.RANGES[0], sculpt.RANGES[1], (65., 252.))


HEIGHT=(78.,82.5,87.,90.8,95.6,102.,110.,118.,126.,134.,142.,151.,161.,174.,185.)

BREADTH=(41.,55.5,66.,69.8,74.4,79.0,83.1,85.8,87.63,88.23,88.4,87.6,85.1,80.,74.)

WIDTH=PchipInterpolator(HEIGHT,BREADTH)

PROFILE=(86.,98.,111.,128.,143.,165.,185.)

DEPTH=PchipInterpolator(PROFILE,(26.5,31.7,35.4,37.7,38.2,34.7,28.))

CENTERS=PchipInterpolator(PROFILE,(-207.,-204.8,-202.,-198.9,-196.5,-193.5,-187.))

LOW_STATIONS=(78.5,81.,83.5,86.,90.,96.,104.)

LOW_DEPTH=PchipInterpolator(LOW_STATIONS,(5.8,12.4,17.,22.0,28.7,31.5,33.6))

LOW_X=PchipInterpolator(LOW_STATIONS,(-200.,-201.2,-203.0,-205.,-206.8,-205.9,-204.))

NOSE_Z=(107.75,108.5,109.7,111.3,113.,115.,116.5,118.4,120.3,121.65,122.7,123.52,123.9)

NOSE_WIDTH=PchipInterpolator(NOSE_Z,(0.,1.75,3.1,3.58,3.95,4.52,7.8,11.32,12.08,11.56,10.22,6.85,0.))

P=(105.,109.,114.,118.,121.,124.,129.,135.,142.,151.,163.,174.)

AXIAL=PchipInterpolator(P,(-246.,-249.2,-250.5,-249.4,-247.55,-246.35,-245.05,-244.4,-243.3,-241.5,-234.8,-222.))

LATERAL=PchipInterpolator(P,(.030,.026,.024,.022,.023,.021,.021,.021,.021,.024,.030,.033))

WIDTH_NOSE=NOSE_WIDTH

def paired_pads(x,y,z):
    pads=[]
    for side in (-1.,1.):
        u=side*y-19.15
        v=z-105.64
        xx=x+.063*v-.036*u
        zz=v+.064*u+.0048*u*u
        pads.append(ellipse(xx,u,zz,(-232.65,0.,0.),(16.35,20.7,16.80)))
    return blend(*pads,.99)

def optical_safe_x(y,z):
    symmetric=np.hypot(y,1.85)
    planes=[]
    for _,cx,cy,cz,hy,hz,ay,az in EYES:
        u=(abs(cy)-symmetric-hy-.73)/np.tan(np.deg2rad(ay))
        v=(abs(z-cz)-hz-.73)/np.tan(np.deg2rad(az))
        allowed=.5*(u+v+np.hypot(u-v,1.28)-1.28)
        planes.append(cx-allowed+.08)
    return -blend(-planes[0],-planes[1],1.55)

def nasal_front(y,z):
    t=np.clip(z,P[0],P[-1])
    profile=AXIAL(t)+LATERAL(t)*y*y
    return -blend(-profile,-optical_safe_x(y,z),2.5)

def bridge(x,y,z):
    nose_width=15.4+8.2*S((z-126.)/41.)
    section=nasal_front(y,z)-x
    depth=15.4+2.0*S((z-127.)/25.)
    front_back=-blend(-section,-(x-(nasal_front(y,z)+depth)),2.8)
    edge=(abs(y)-nose_width)*.87
    topbottom=np.maximum((105.-z)*.93,(z-175.)*.77)
    return -blend(-front_back,-np.maximum(edge,topbottom),4.8)

def lower_face(dome,jaw,x,y,z):
    chin=ellipse(x+.94*(z-94.1),y,z,(-208.8,0.,94.1),(23.0,48.2,16.1))
    pads=[]
    for side in (-1.,1.):
        u=side*y-19.55
        v=z-105.75
        zz=v+.071*u+.0035*u*u
        xx=x+.042*v-.061*u
        pads.append(ellipse(xx,u,zz,(-232.05,0.,0.),(16.25,20.75,16.95)))
    deep_under=2.65*S((-x-220.)/13.)*(1.-S((abs(y)-31.)/16.))
    deep_under=deep_under*(1.-S((z-101.)/11.))
    head=blend(blend(dome,jaw+deep_under,7.5),chin,4.3)
    return blend(head,blend(*pads,.92),3.68)

def frontal_envelope(x,y,z):
    u=abs(y)
    t=np.clip(z,HEIGHT[0],HEIGHT[-1])
    sagittal=np.clip(z,PROFILE[0],PROFILE[-1])
    base_z=np.clip(z,LOW_STATIONS[0],LOW_STATIONS[-1])
    reveal=1.-S((z-88.)/16.)
    center=CENTERS(sagittal)+reveal*(LOW_X(base_z)-CENTERS(sagittal))
    depth=DEPTH(sagittal)+reveal*(LOW_DEPTH(base_z)-DEPTH(sagittal))
    lift=1.72*S((z-165.)/36.)*(1.-S((u-19.)/47.))*(1.-S((z-222.)/20.))
    lift=lift*S((-x-169.)/12.)
    base=sculpt.head_volume(x,y,z-lift,soft_inner_brow=True,lower_profile=lower_face,bridge_profile=bridge,molded_panels=False)
    # Carry the measured transverse outline on the flanks. Its broad
    # section withdraws centrally beneath the two pads.
    rear_return=(8.1+2.4*np.exp(-((z-97.)/10.5)**2))*(1.-S((u-17.)/35.))
    rear_return=rear_return*S((z-81.)/5.2)*(1.-S((z-109.)/12.))
    shell=(np.hypot((x-center-rear_return)/depth,y/WIDTH(t))-1.)*37.
    # A rounded lower cup closes before the front beneath the lobes.
    # Its section moves up at the front and both sides, not at one height.
    a=(x+199.)/29.
    b=y/60.
    lower=(77.4+3.45*a*a+2.5*b*b-z)/np.sqrt(1.+(.2379*a)**2+(.0833*b)**2)
    limits=np.maximum((z-173.7)*.74,(x+174.)*.96)
    cheek=-blend(-shell,-(-blend(-lower,-limits,2.9)),3.4)
    body=blend(base,cheek,4.6)
    # Both shades are cut from the same surface in the visible joint.
    weight=S((-x-228.)/12.)*(1.-S((u-10.)/7.2))
    weight=weight*S((z-109.5)/6.)*(1.-S((z-128.4)/11.))
    return body+weight*(bridge(x,y,z)-body)

def cap_field(x,y,z):
    w=WIDTH_NOSE(np.clip(z,NOSE_Z[0],NOSE_Z[-1]))
    pigment=np.maximum(np.maximum(abs(y)-w,NOSE_Z[0]-z),z-NOSE_Z[-1])
    back=nasal_front(y,z)+3.2+1.5*(1.-S((z-111.)/8.))
    return np.maximum(np.maximum(bridge(x,y,z),x-back),pigment)

def nose_parts():
    cap=to_mf(mesh_sdf(((-257.,-233.),(-16.,16.),(106.,126.)),cap_field,.16))
    peg=mf.Manifold.cylinder(7.,2.72,2.85,56).rotate((0.,90.,0.)).translate((-245.8,0.,111.2))
    print('cap/peg shared volume',(cap^peg).volume(),flush=True)
    solid=cap+peg
    for e in EYES:
        print('optic design margin before final check',e[0],(solid^optic_manifold(e,.56)).volume(),flush=True)
        solid-=optic_manifold(e,.56)
    return cleaned_shell(solid,'nasal cap and original peg'),cap,peg

STATIONS=(73.15,75.6,77.9,80.6,83.6,86.8,90.8,95.6,102.,110.,119.)

JAW_WIDTH=np.array((0.,29.4,41.15,52.15,60.,64.7,70.0,74.35,79.,83.02,86.10))

JAW_DEPTH=np.array((0.,11.35,16.15,20.65,24.05,26.5,28.65,30.6,32.75,35.0,36.55))

aspect=np.empty_like(JAW_WIDTH)
aspect[1:] = np.square(JAW_DEPTH[1:] / JAW_WIDTH[1:])
aspect[0] = aspect[1]


AXIS=PchipInterpolator(STATIONS,(-211.6,-211.95,-211.88,-211.29,-210.62,-209.6,-207.95,-206.55,-204.6,-202.5,-200.45))

AXIS_V=AXIS.derivative()

D2=PchipInterpolator(STATIONS,JAW_DEPTH*JAW_DEPTH)

D2_V=D2.derivative()

ASPECT=PchipInterpolator(STATIONS,aspect)

ASPECT_V=ASPECT.derivative()

def under_bowl(x,y,z):
    station=np.clip(z,STATIONS[0],STATIONS[-1])
    center=AXIS(station)
    ratio=ASPECT(station)
    offset=x-center
    d2=D2(station)+D2_V(STATIONS[0])*np.minimum(0.,z-STATIONS[0])
    height_slope=ASPECT_V(station)*y*y-2.*offset*AXIS_V(station)-D2_V(station)
    metric=np.sqrt((2.*offset)**2+(2.*ratio*y)**2+height_slope**2+3.)
    return (offset*offset+ratio*y*y-d2)/metric

def whole_jaw(x,y,z):
    existing=frontal_envelope(x,y,z)
    if not np.any(z<112.):
        return existing
    clean=blend(under_bowl(x,y,z),paired_pads(x,y,z+1.0),2.3)
    philtrum=ellipse(x,y,z,(-246.9,0.,104.9),(9.9,1.44,5.85))
    clean=sculpt.difference(clean,philtrum,.96)
    weight=1.-S((z-94.8)/16.6)
    # Give the same full cross-section to the outer and inner shell.
    # At the rear it returns into the existing screws and lip.
    weight=weight*(1.-S((x+181.5)/13.5))
    return existing+weight*(clean-existing)

def face_field(x, y, z):
    u = abs(y)
    surface = whole_jaw(x, y, z)
    zf = np.clip(z - 151., 0., 65.)
    center_line = 16.05 + .114*zf + .00019*zf*zf
    panel = .60*np.exp(-((u - center_line)/1.11)**2)
    panel = panel*S((z - 154.)/12.)*(1. - S((z - 209.)/9.))*S((-x - 193.)/20.)
    seam = 153.7 + .46*(u - 59.) + .0035*(u - 59.)**2
    temple = .45*np.exp(-((z - seam)/1.23)**2)
    temple = temple*S((u - 57.)/6.5)*S((85.3 - u)/5.5)*S((-x - 186.)/14.5)
    return surface + panel + temple


def bezier(controls,t):
    t=np.asarray(t,dtype=float)[...,None]
    p0,p1,p2,p3=controls
    return (1.-t)**3*p0+3.*(1.-t)**2*t*p1+3.*(1.-t)*t*t*p2+t**3*p3

EAR_BEZIERS = np.asarray((
    ((25.8, 204.0), (27.000000000000004, 214.65699112518095), (54.5098562531875, 242.7495), (70.45213134751967, 242.7495)),
    ((70.45213134751967, 242.7495), (83.09714373999134, 242.7495), (92.75196015713372, 192.00000000000003), (81.85, 166.65)),
    ((81.85, 166.65), (76.88075420542928, 157.18790516516725), (24.222280473006876, 189.98854750234136), (25.8, 204.0)),
))
BOUNDARY = np.vstack([bezier(curve, np.linspace(0., 1., 40))[:-1] for curve in EAR_BEZIERS])
NEXT = np.roll(BOUNDARY, -1, axis=0)
RIM = sculpt.EAR_RIM

def root_height(y):
    # The measured lower dark boundary curves into the side of the crown.
    r = abs(y) - 28.
    return 203.74 - .088*r - .00990*r*r


def ear_sections(y,z):
    u,h=np.broadcast_arrays(abs(y),z)
    inside=np.zeros(u.shape,dtype=bool)
    closest=np.full(u.shape,np.inf)
    for a,b in zip(BOUNDARY,NEXT):
        v=b-a
        py=u-a[0]
        pz=h-a[1]
        t=np.clip((py*v[0]+pz*v[1])/(v@v),0.,1.)
        closest=np.minimum(closest,(py-t*v[0])**2+(pz-t*v[1])**2)
        if abs(v[1])>1.e-9:
            inside^=((a[1]>h)!=(b[1]>h))&(u<a[0]+v[0]*pz/v[1])
    profile=np.where(inside,-1.,1.)*np.sqrt(closest)+RIM
    # Rotate the cavity around its measured apex. The near opening faces
    # the viewer in the skew and the far opening narrows.
    opening=-176.25+.225*(u-70.452)+.121*(h-242.75)
    # This well has one continuously curved axial floor.
    seat_inside=np.maximum(-profile,0.)
    fade=1.-np.exp(-(seat_inside/3.75)**2)
    dome=np.exp(-((u-62.)/26.)**2-((h-208.)/35.)**2)
    cup=fade*(3.35+5.35*dome)
    floor=opening+.72+cup
    root=12.2*sculpt.smooth((236.-h)/40.)*sculpt.smooth((82.-u)/27.)
    rear=opening+3.45+cup+2.52*sculpt.smooth((230.-h)/25.)+4.25*sculpt.smooth((205.-h)/25.)+root
    advance = .117*(z - 242.75)
    opening += advance
    floor += advance
    rear += advance
    rear_limit = -173.7 + 5.5*S((z - 199.)/23.)
    rear = blend(rear, rear_limit, 2.15)
    rear = -blend(-rear, -(floor + 2.75), 1.22)
    return profile, opening, floor, rear


def recess(profile,y,z):
    edge=root_height(y)-z
    return -blend(-profile,-edge,1.35)

def seat_sections(y,z):
    p,opening,floor,rear=ear_sections(y,z)
    return recess(p,y,z),opening,floor,rear

def liner(x,y,z):
    p,_,floor,_=seat_sections(y,z)
    depth = np.maximum(x - floor + .28, floor - 1.56 - x)
    return -blend(-(p + .77), -depth, .40)

def curved_disk(x,y,z,eye):
    name,cx,cy,cz,hy,hz,ay,az=eye
    u=np.sign(cy)*(y-cy)
    v=z-cz
    r=np.hypot(u,v)
    slope=np.interp(r,(4.,10.,14.,17.,19.6),(.025,.054,.102,.215,.272))
    stop=np.interp(r,(8.,12.,16.,19.),(.22,.42,1.45,3.4))
    axial=slope*u
    cant=np.where(axial>0., stop*np.tanh(axial/stop), axial)
    centre=-222.16 if name=='Cam' else -221.96
    front=centre+cant+.84*np.exp(-(r/9.2)**2)
    back=front+1.73+.25*np.exp(-(r/11.)**2)
    surface=-blend(-(front-x),-(x-back),.46)
    plate=-blend(-surface,-(r-17.45),.31)
    d=np.maximum(cx-x,0.)
    hy=hy+.67+d*np.tan(np.deg2rad(ay))
    hz=hz+.67+d*np.tan(np.deg2rad(az))
    if name=='Cam':
        inner=(r-np.hypot(hy,hz))*.58
    else:
        a=abs(u)-hy
        b=abs(v)-hz
        inner=-blend(-a,-b,.62)
    return -blend(-plate,inner,.66)

def backing_for(eye):
    _,_,cy,cz,*_=eye
    def volume(x,y,z):
        u=y-cy
        # A shallow rear overlap follows the lower arc of the dark insert.
        t=z-(cz-22.45+.013*u*u+.12*(x+215.0))
        return ellipse(x,u,t,(-220.8,0.,0.),(11.8,20.5,2.05))
    return to_mf(mesh_sdf(((-235.,-207.),(cy-22.,cy+22.),(114.,131.)),volume,.36))
