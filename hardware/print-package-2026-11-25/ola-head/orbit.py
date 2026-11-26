"""Two genuinely open pupil cups with canted amber irises and swept brow liners."""
import numpy as np
import trimesh
import manifold3d as mf
from head_surface import W,to_mesh,to_mf,optic_manifold,EYES

def morph(u,dz):
    r=np.hypot(u,dz)
    fade=np.clip((35.-r)/12.,0.,1.)
    return (.235*u+1.05)*fade*fade*(3.-2.*fade)

THETA=np.linspace(0.,2.*np.pi,192,endpoint=False)

def cant(r):
    slope=np.interp(r,[12.9,13.7,15.,17.,19.3],[.05,.09,.12,.15,.19])
    linear=slope*r*np.cos(THETA)
    limit=np.interp(r,[13.,16.,19.3],[.44,.90,1.6])
    return np.where(linear>0.,limit*np.tanh(linear/limit),linear)

def stations_mesh(rows,f):
    pts=[]
    for r,x in rows:
        pts.append(np.column_stack((np.broadcast_to(x,THETA.shape),
                   f[2]+np.sign(f[2])*r*np.cos(THETA),142.+r*np.sin(THETA))))
    n=len(THETA)
    faces=[]
    for j in range(len(rows)):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            c=((j+1)%len(rows))*n+(i+1)%n
            d=((j+1)%len(rows))*n+i
            faces.extend(((a,b,c),(a,c,d)))
    m=trimesh.Trimesh(np.vstack(pts),faces)
    if m.volume<0:m.invert()
    return to_mf(m)

def ring_mesh(profile,f):
    return stations_mesh([(r,x+cant(r)) for r,x in profile],f)

def eye_parts(f):
    # Measured limiting rectangular corner rays determine the allowable
    # axial station of each *complete circle*. All sections remain round.
    iris=ring_mesh([(13.,-222.37),(13.26,-222.46),(13.8,-222.56),
        (15.,-222.94),(17.,-223.55),(18.8,-224.00),(19.27,-223.95),
        (19.40,-223.65),(19.40,-222.45),(18.8,-222.55),(17.,-222.12),
        (15.,-221.52),(13.8,-221.17),(13.,-221.02)],f)
    # A circular mouth transitions to the actual smaller sensor windows.
    # The far end is a rounded rectangular aperture; the tube is open.
    front_r=12.80
    front_x=-222.22+cant(front_r)
    rear_x=f[1]-.34
    dy=f[4]+(f[1]-rear_x)*np.tan(np.deg2rad(f[6]))+.84
    dz=f[5]+(f[1]-rear_x)*np.tan(np.deg2rad(f[7]))+.84
    rear_r=np.minimum(dy/np.maximum(.001,abs(np.cos(THETA))),
                      dz/np.maximum(.001,abs(np.sin(THETA))))+.22
    ring=[(front_r,front_x)]
    ring.extend([(r,x+cant(r)) for r,x in ((12.82,-220.88),(13.,-220.88),
                    (13.8,-221.03),(15.,-221.38),(17.,-221.98),
                    (18.8,-222.41),(19.55,-222.25),(19.55,-220.10))])
    ring.append((rear_r+1.15,rear_x))
    ring.append((rear_r,rear_x))
    for w in (.67,.33):
        rr=front_r*(1.-w)+rear_r*w
        xx=front_x*(1.-w)+rear_x*w
        ring.append((rr,xx))
    black=stations_mesh(ring,f)
    for item in (iris,black):
        assert abs((item^optic_manifold(f,.30)).volume())<.00001,f[0]
    return iris,black

def almond(f,extra=0.):
    # Projected border follows a convex upper arch and a shallower
    # lower lid. Front loading uses a modest draft and a rear shoulder.
    ts=np.linspace(0.,2.*np.pi,160,endpoint=False)
    side=np.sign(f[2])
    rings=[]
    for axial,relief in ((-264.,1.1),(-228.,.45),(-217.4,0.)):
        u=(27.2+extra+relief)*np.cos(ts)
        sn=np.sin(ts)
        z=(np.where(sn>=0.,22.3,21.1)+extra+relief)*sn*(.91+.09*abs(sn))+.12*u
        rings.append(np.column_stack((axial+.235*u,f[2]+side*u,142.+z)))
    # Constructing a convex hull connects the drafted sections. The
    # contour is convex in each plane, including its two tear corners.
    return mf.Manifold.hull_points(np.vstack(rings))

def liners(c,hardware):
    parts={}
    for f in EYES:
        name=f[0]
        iris,disk=eye_parts(f)
        # Trim only the actual device region at the deep, temporal end.
        physical=hardware['D21_Camera_OEM' if name=='Cam' else 'D21_ToF']
        iris-=physical
        disk-=physical
        # One enclosing collar, in the dark cup, joins its body to the
        # curved border. The amber front stays proud of the backplate.
        collar=ring_mesh([(19.60,-223.82),(20.1,-224.05),(21.2,-222.50),
                          (21.2,-220.25),(19.32,-220.22),(19.32,-221.75),
                          (19.60,-221.75)],f)
        region=almond(f)
        # The crop is restricted to the front of the visible mask.
        liner=(c^region)+disk+collar
        cavity=almond(f,.18)
        iris_entry=mf.Manifold.batch_hull([iris.translate((x,y,z)) for x in (-10.,.13)
                     for y,z in ((0.,.13),(0.,-.13),(.13,0.),(-.13,0.))])
        liner-=iris_entry
        liner=liner-physical-optic_manifold(f,.56)
        prefix="D21_CAM_primary_" if name=="Cam" else "D21_TOF_primary_"
        for fastener,screw in hardware.items():
            if not fastener.startswith(prefix) or "_fullM2" not in fastener:
                continue
            # The screw enters with the populated board from the rear.
            screw_path=mf.Manifold.batch_hull([screw.translate((x,y,z)) for x in (-.25,24.)
                       for y,z in ((0.,.24),(0.,-.24),(.24,0.),(-.24,0.))])
            liner-=screw_path
        # The drafted patch seats in the thickened orbital wall. Its
        # rear stop is 0.18 mm beyond the plug. Cup and iris also have
        # a straight entry corridor where they extend beyond that patch.
        c-=cavity.translate((.18,0.,0.))
        assembly=mf.Manifold.batch_hull([shape.translate(delta)
                   for shape in (iris,disk,collar)
                   for delta in ((-18.,0.,0.),(.2,0.,0.),(0.,.18,0.),
                                 (0.,-.18,0.),(0.,0.,.18),(0.,0.,-.18))])
        c=c-assembly-optic_manifold(f,.60)
        parts['Ola_Iris_'+name]=iris
        parts['Ola_Insert_'+name]=liner
    # The assembled cups occupy the optical bores through the mask. Drop
    # the two isolated central plugs left behind their annular pockets.
    sections=sorted(c.decompose(),key=lambda a:-a.volume())
    for plug in sections[1:]:
        if plug.volume()>1.:
            x0,y0,z0,x1,y1,z1=plug.bounding_box()
            assert -220.<x0<x1<-214. and 30.<abs(y0)<49. and 30.<abs(y1)<49. and 132.<z0<z1<152.
    return sections[0],parts
