"""Generate new shell and cavity from the dimensioned sagittal and transverse sketches."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.ndimage import distance_transform_edt
from head_profiles import make_sketch,Oval,ear,fair,wx,wz,EX,EZ,HEAD_DX,HEAD_DZ,NOSE_DX,SS
from mesh_core import contour
from mesh_core import export
def create(ref,step=.85):
    sk=make_sketch(ref)
    skull=Oval(sk['Czaszka'],ref['front']['jednostka_px']*(80/21)/2,0,43.0)
    tilt=np.radians(9.0)  # sagittal slope of the long cheek-pad ellipsoid
    median=Oval(sk['Profil_posrodkowy'],18.2,0,50.)
    o=np.array([-291+HEAD_DX,-101,74.])
    axes=[np.arange(a,b,step,dtype='f') for a,b in zip(o,[-60+HEAD_DX,102,282+HEAD_DZ])]
    x=axes[0][None,:];y=axes[1][:,None]
    F=np.empty((len(axes[2]),len(axes[1]),len(axes[0])),np.float32)
    for i,z in enumerate(axes[2]):
        z=float(z);a=skull.field(x,y,z)
        # Below the nose the median sagittal rail and the two lateral cheek
        # extremities define ONE transverse half-oval. It keeps the original
        # point and tangent on the sagittal outline all the way to the flat base.
        # Opening the section laterally avoids a pair of creases where a narrow
        # central oval used to intersect the wider skull.
        py=41-(z-EZ)/SS
        h=np.clip((py-45.)/8.,0.,1.);h=h*h*(3.-2.*h)
        median.width=14.6
        bridge=fair(a,median.field(x,y,z),8.5)
        u=np.clip((142.-z)/36.7,0.,1.); lift=(62.37-61.43)*SS*u*u*(3.-2.*u)
        sc,sx,sy,sh=skull.section(z+lift);mc,mx,my,mh=median.section(z)
        # Circular-in-angle oval runout: the side point and sagittal tangent
        # are fixed. Above the pad the separate nose bridge takes over.
        front=np.minimum(sc-sx,mc-mx)
        half=np.clip(np.abs(y)/max(sy,.1),0,1)
        fall=np.sqrt(np.maximum(0,1-half*half))
        # Extending the central sagittal station with cos^6 on the actual
        # breadth yields a single broad convex run under both whisker pads.
        fore=sc-sx*fall+(front-(sc-sx))*fall**6
        forefield=np.minimum(x-fore,sc+sx*fall-x)
        forefield=np.minimum(forefield,sy-np.abs(y))
        if sh>0:
            # The median ends 3.7 mm lower than the skull drawing. Continue
            # its own true elliptical section down to the tangent bottom line.
            forefield=median.field(x,y,z)
        else:
            forefield=forefield/np.maximum(1.,np.abs(half/(.16+fall))*(sx/sy))
        a=bridge*(1.-h)+forefield*h
        # The two whisker pads are genuine triaxial ellipsoids; no separate groove.
        # Their sagittal forward tangent is below the foremost dark nose.
        for sign in (-1,1):
            dx=x-(wx(7.965)+NOSE_DX+45.7);dz=z-(wz(49.)-10.6)
            lx=np.cos(tilt)*dx-np.sin(tilt)*dz
            lz=np.sin(tilt)*dx+np.cos(tilt)*dz
            # Two ovals rise gently toward their outer cheek. Their undersides
            # meet the short median chin by a broad tangent transition.
            yy=(y*sign-22.0);az=np.radians(14.)
            across=yy*np.cos(az)+lz*np.sin(az)
            vertical=-yy*np.sin(az)+lz*np.cos(az)
            pad=(1-np.sqrt((lx/44.0)**2+(across/30.2)**2+(vertical/22.1)**2))*22.1
            a=fair(a,pad,11.5)
        # Real spherical orbital dish. Its perimeter rolls into the cheek
        # with a 9 mm C2 blend, independently of the removable dark lens funnel.
        from head_parts import eye_coordinate
        for key in ('Cam','ToF'):
            B,q,h=eye_coordinate(key);r=42.;center=q-B[:,0]*(r-6.5)
            dx=x-center[0];dy=y-center[1];dz=z-center[2]
            u=B[0,0]*dx+B[1,0]*dy+B[2,0]*dz
            v=B[0,1]*dx+B[1,1]*dy
            w=B[0,2]*dx+B[1,2]*dy+B[2,2]*dz
            distance=(np.sqrt((u/42.)**2+(v/59.)**2+(w/50.)**2)-1)*42.
            a=-fair(-a,-distance,9.)
        F[i]=a
    from nape_section import table,field_at,START
    spec=table(F,o,step)
    for i,z in enumerate(axes[2]):
        z=float(z);a=F[i];rear=field_at(x,y,z,spec)
        u=np.clip((x-START+1.5)/3.,0.,1.);u=u*u*(3-2*u)
        a=a*(1-u)+rear*u
        if z>wz(31.5)-40.:a=fair(a,ear(x,y,z),11.)
        F[i]=a
    return F,o
def level(field,o,step,reduction):
    for offset in (.0137,-.0091,.0271):
        for reduce in (reduction,.36,0.):
            try:return contour(field,o,step,level=offset,reduce=reduce)
            except ValueError:continue
    raise ValueError('Niezamknięta izopowierzchnia')
def run(source,folder,step):
    folder.mkdir(exist_ok=True,parents=True);ref=json.loads(source.read_text(encoding='utf-8-sig'))['rzuty']
    field,o=create(ref,step)
    export(level(field,o,step,.72),folder/'surface.stl')
    grad=np.gradient(field,step);norm=np.sqrt(sum(a*a for a in grad));del grad
    dist=field/np.maximum(norm,.12)
    dist=np.where(field>0,np.minimum(dist,distance_transform_edt(field>0)*step),dist)
    export(level(np.asarray(dist-2.85,dtype='f'),o,step,.74),folder/'cavity.stl')
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),float(sys.argv[3]))


