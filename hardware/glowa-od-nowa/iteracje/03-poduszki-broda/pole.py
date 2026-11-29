"""Muzzle in neutral assembly millimetres. Two closed triaxial ovals blend into one lower skull."""


import numpy as np

from head_profiles import make_sketch, Oval, fair, EZ,SS,wx,wz,NOSE_DX


def smooth(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u**3*(10.+u*(-15.+6.*u))


def core(skull,median,x,y,z):
    a=skull.field(x,y,z)
    h=np.clip((41.-(z-EZ)/SS-45.)/8.,0.,1.)
    h=h*h*(3.-2.*h)
    bridge=fair(a,median.field(x,y,z),8.5)
    u=np.clip((142.-z)/36.7,0.,1.)
    sc,sx,sy,sh=skull.section(z+(62.37-61.43)*SS*u*u*(3.-2.*u))
    mc,mx,_,_=median.section(z)
    half=np.clip(abs(y)/max(sy,.1),0,1)
    fall=np.sqrt(np.maximum(0,1.-half**2))
    fore=sc-sx*fall+(min(sc-sx,mc-mx)-(sc-sx))*fall**6
    front=np.minimum(np.minimum(x-fore,sc+sx*fall-x),sy-abs(y))
    front=median.field(x,y,z) if sh>0 else front/np.maximum(1.,abs(half/(.16+fall))*(sx/sy))
    return bridge*(1.-h)+front*h


def original_pad(x,y,z):
    rx,ry,rz=44.,30.2,22.1
    dx=x-(wx(7.965)+NOSE_DX+45.7); dz=z-(wz(49.)-10.6)
    th,al=np.radians([9.,14.])
    lx=np.cos(th)*dx-np.sin(th)*dz
    lz=np.sin(th)*dx+np.cos(th)*dz
    yy=y-22.
    across=yy*np.cos(al)+lz*np.sin(al)
    high=-yy*np.sin(al)+lz*np.cos(al)
    return rz*(1.-np.sqrt((lx/rx)**2+(across/ry)**2+(high/rz)**2))


def pad(x,y,z):
    # Long axis runs from the front-medial end into the upper outer cheek.
    dx=x+258.;dy=y-21.5;dz=z-145.
    yaw,roll=np.radians([14.,10.])
    length=dx*np.cos(yaw)+dy*np.sin(yaw)
    cross=-dx*np.sin(yaw)+dy*np.cos(yaw)
    tilt=np.radians(6.)
    axial=length*np.cos(tilt)+dz*np.sin(tilt)
    upright=-length*np.sin(tilt)+dz*np.cos(tilt)
    width=cross*np.cos(roll)+upright*np.sin(roll)
    height=-cross*np.sin(roll)+upright*np.cos(roll)
    return 22.*(1.-np.sqrt((axial/41.)**2+(width/28.5)**2+(height/22.)**2))


def chin_oval(x,y,z):
    angle=np.radians(8.)
    dx=x+261.; dz=z-120.6
    long=dx*np.cos(angle)-dz*np.sin(angle)
    high=dx*np.sin(angle)+dz*np.cos(angle)
    return 8.6*(1.-np.sqrt((long/22.)**2+(y/13.5)**2+(high/8.6)**2))


def dish(value,x,y,z):
    from head_parts import eye_coordinate
    for key in ("Cam","ToF"):
        B,q,_=eye_coordinate(key)
        center=q-B[:,0]*35.5
        dx=x-center[0];dy=y-center[1];dz=z-center[2]
        u=B[0,0]*dx+B[1,0]*dy+B[2,0]*dz
        v=B[0,1]*dx+B[1,1]*dy
        w=B[0,2]*dx+B[1,2]*dy+B[2,2]*dz
        cut=(np.sqrt((u/42.)**2+(v/59.)**2+(w/50.)**2)-1.)*42.
        value=-fair(-value,-cut,9.)
    return value


def fields(ref,spacing):
    from scipy.spatial import ConvexHull
    from head_parts import nose_yz
    outline=ConvexHull(nose_yz()).equations
    sketch=make_sketch(ref)
    skull=Oval(sketch['Czaszka'],ref['front']['jednostka_px']*(80/21)/2,0,43.)
    median=Oval(sketch['Profil_posrodkowy'],14.6,0,50.)
    origin=np.array([-318.,-73.,93.])
    xx,yy,zz=[np.arange(a,b,spacing) for a,b in zip(origin,[-207.,74.,175.])]
    x,y=xx[None,:],yy[:,None]
    before=np.empty((len(zz),len(yy),len(xx)),'f')
    after=np.empty_like(before)
    for i,z in enumerate(zz):
        base=core(skull,median,x,y,z)
        old=fair(fair(base,original_pad(x,y,z),11.5),original_pad(x,-y,z),11.5)
        # Pull the median support back below the pads. Its low sagittal arc
        # rises gently before it reaches the unchanged throat.
        old=dish(old,x,y,z)
        lower=1.-smooth(126.,151.,z)
        chin=core(skull,median,x-6.6*lower,y,z-3.0*lower)
        chin=fair(chin,chin_oval(x,y,z),8.)
        chin=dish(chin,x,y,z)
        new=fair(fair(chin,pad(x,y,z),11.5),pad(x,-y,z),11.5)
        weight=smooth(-221.,-251.,x)*(1.-smooth(40.,64.,abs(y)))*(1.-smooth(151.,166.,z))
        outside=np.maximum.reduce([a*y+b*z+c for a,b,c in outline])
        socket=1.-smooth(.8,15.,outside)
        before[i]=old
        after[i]=old+(new-old)*weight*(1.-socket)
    return before,after,origin
