"""Interfaces of the new head. Axial eye seats in one cheek panel; rear-open enclosure.
Dimensions in mm, native source assemblies registered without changing their internal geometry."""
import sys,json
from pathlib import Path
import numpy as np
import manifold3d as mf
from mesh_core import M,readmesh,export,box,cylx
from head_profiles import HEAD_DX,HEAD_DZ,NOSE_DX,EX,EZ,wx,wz
EYE_SPEC={'Cam':(-227.,40.,4.25,4.25,51.,33.5),'ToF':(-218.4,-40.,4.1,2.8,27.75,30.5)}
YAW=18.
PITCH=4.
CAM_DEPTH=7.2
TOF_DEPTH=7.8
def pose(B,p):return np.c_[B,p]
def transform(s,B,p):return s.transform(pose(B,p))
def eye_coordinate(key):
    cx,y,*_=EYE_SPEC[key]
    yaw=np.radians(np.sign(y)*YAW);pit=np.radians(PITCH)
    ax=np.array([np.cos(yaw)*np.cos(pit),-np.sin(yaw)*np.cos(pit),-np.sin(pit)])
    lat=np.array([np.sin(yaw),np.cos(yaw),0.])
    B=np.column_stack((ax,lat,np.cross(ax,lat)))
    q=np.array([-255.85,y,EZ])
    h=CAM_DEPTH if key=='Cam' else TOF_DEPTH
    return B,q,h
def move_module(obj,key):
    cx,y,*_=EYE_SPEC[key];B,q,h=eye_coordinate(key)
    return transform(obj,B,q+B@np.array([h,0,0])-B@np.array([cx,y,142.]))
def local_field(key,margin=.12,limit=-112):
    _,_,w,h,ay,az=EYE_SPEC[key];B,q,depth=eye_coordinate(key)
    # The ToF has three optical areas above each other in the original front
    # plane X=-218.4. Keep the complete union at the stated half field angles.
    windows=[(0.,0.,w,h)] if key=='Cam' else [
        (.099718,1.695688,.30,.30),(.019718,-.274312,.70,1.07),
        (.099718,-2.304312,.40,.36)]
    pts=[]
    for u in (depth+.17,limit):
        for v,z,dy,dz in windows:
            a=dy+margin+max(0,depth-u)*np.tan(np.radians(ay))
            b=dz+margin+max(0,depth-u)*np.tan(np.radians(az))
            pts.extend((u,v+i,z+j) for i in [-a,a] for j in [-b,b])
    return M.hull_points(pts)

def rounded_field(key,d):
    """Ruled elliptical funnel enclosing all four corners of the real fields."""
    _,_,w,h,ay,az=EYE_SPEC[key]
    cy,cz=(0.,0.) if key=='Cam' else (.06,-.32)
    if key=='ToF':w,h=.82,2.52
    # The rounded mouth is the convex hull of two parallel elliptical loops.
    # sqrt(2) encloses a rectangular ray bundle, including diagonal rays.
    ring=np.arange(112)*2*np.pi/112
    points=[]
    for u in (-48.,d+.35):
        dist=max(0,d+.35-u)
        ry=np.sqrt(2.)*(w+.38+dist*np.tan(np.radians(ay)))
        rz=np.sqrt(2.)*(h+.38+dist*np.tan(np.radians(az)))
        points.extend(np.c_[np.full(len(ring),u),cy+ry*np.cos(ring),cz+rz*np.sin(ring)])
    return M.hull_points(points)
def socket(outer,skin,key):
    B,q,d=eye_coordinate(key)
    T=lambda o:transform(o,B,q)
    seat=8.6
    def oval(a,b,ry,rz):
        return cylx(a,b,1.,0,0).scale([1.,ry,rz])
    block=outer^T(oval(-28,seat+2.3,27.3,23.4))
    skin=(skin+block)-T(oval(-45,seat,25.05,21.15))-T(oval(seat-.01,20.,20.85,17.65))
    # The insert continues to the real optical front. Its closed rear annulus
    # shields the PCB; only the complete optical field passes through the opening.
    plug=outer^T(oval(-42,seat-.08,24.79,20.89))
    # Black open lens bezel seated in the broad cheek-coloured orbital dish.
    # The ellipsoidal front lip is hollow; no material spans any optics.
    crown=M.sphere(1,96).scale([5.8,16.8,15.05]).translate([6.6,0,0])
    plug=plug+(T(crown)^T(oval(-20,seat-.08,24.79,20.89)))
    rear=cylx(d-.88 if key=='Cam' else d-1.31,25,12.65,0,0)
    # Circular entrance of the black funnel widens ahead of the rectangular
    # optical tolerance envelope; the true OEM pupil sits at the rear.
    channel=rounded_field(key,d)
    dish=M.sphere(1,128).scale([15.2,22.4,19.3]).translate([-11.1,0,1.35])
    plug=plug-T(channel)-T(rear)-T(dish)
    if key=='ToF':
        for v in (6.3,-6.4):
            # Two original M2 heads sit 0.75 ahead of the optical IC.
            plug=plug-T(cylx(d-1.24,d+3.0,2.35,v,-2.51))
    return skin,plug
def nose_yz():
    # Rounded triangle controlled by three circles in the frontal YZ plane.
    pts=[]
    for y,z,r in [(-8.5,EZ-29,3.4),(8.5,EZ-29,3.4),(0,EZ-40.7,1.45)]:
        for a in np.linspace(0,2*np.pi,40,endpoint=False):pts.append([y+r*np.cos(a),z+r*np.sin(a)])
    return np.asarray(pts)
def nose(outer,skin):
    yz=nose_yz();cx=wx(7.965)+NOSE_DX;at=cx+13.6;zc=EZ-33.
    def punch(x0,x1,scale):
        scaled=(yz-[0,zc])*scale+[0,zc]
        return M.hull_points([[x,*p] for x in (x0,x1) for p in scaled])
    female=punch(cx-8,at+.14,1.025)
    sleeve=(outer^punch(cx-5,at+2.4,1.17))-female
    reach=26.0  # Move the hand-operated keeper into the open rear chamber.
    tenon=box([at-.1,-4.3,zc-3.0],[at+8.6+reach,4.3,zc+3.0])
    hole=box([at-.2,-4.53,zc-3.22],[at+9.0+reach,4.53,zc+3.22])
    # A keyed sleeve transmits the retaining load to the nose seat and prevents rotation.
    inner_stop=box([at-.8,-6.5,zc-4.8],[at+2.40+reach,6.5,zc+4.8])
    sleeve=sleeve+(outer^inner_stop)
    skin=((skin+sleeve)-female)-hole
    nose_cap=M.sphere(1,96).scale([6.5,13.6,8.3]).translate([cx+4.45,0,zc+1.0])
    nose_face=(outer+nose_cap)^punch(cx-9,at,1.0)
    plug=nose_face+tenon
    for s in [-1,1]:
        z=EZ-30.;y=6.0*s
        hits=nose_face.ray_cast([cx-10,y,z],[at+4,y,z])
        x=hits[0].position[0]
        drill=M.sphere(1,44).scale([5.2,2.4,1.7]).rotate([s*15,0,s*13]).translate([x+1,y,z])
        plug=plug-drill
    # Rigid transverse locking pin; its rectangular land rests against the inside seat.
    slot=box([at+2.52+reach,-6,zc-1.35],[at+4.86+reach,6,zc+1.35])
    plug=plug-slot
    pin=box([at+2.7+reach,-8.0,zc-1.14],[at+4.68+reach,7.0,zc+1.14])+box([at+2.4+reach,6.5,zc-2.4],[at+5.1+reach,9.4,zc+2.4])
    return skin,plug,pin
def generate(folder,out):
    out.mkdir(parents=True,exist_ok=True);outer=readmesh(folder/'surface.stl');inner=readmesh(folder/'cavity.stl')
    skin=outer-inner
    parts={}
    for n in EYE_SPEC:skin,parts['Oko_'+n]=socket(outer,skin,n)
    skin,parts['Nos'],parts['Rygiel_nosa']=nose(outer,skin)
    parts['Czaszka']=skin
    stats={}
    for n,s in parts.items():
        export(s,out/(n+'.stl'));stats[n]=[s.num_tri(),len(s.decompose()),round(s.volume(),2)]
    for n in EYE_SPEC:
        B,q,_=eye_coordinate(n);field=transform(local_field(n),B,q)
        stats['pole_'+n]={k:round((p^field).volume(),3) for k,p in parts.items()}
    (out/'pomiary.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':generate(*map(Path,sys.argv[1:3]))

