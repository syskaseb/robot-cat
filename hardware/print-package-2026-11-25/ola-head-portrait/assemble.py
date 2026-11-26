"""Assemble the revised face on the inherited optical carrier and rear head."""
import json

import manifold3d as mf
import numpy as np
import trimesh

from sculpt import WORK
from assemble_head import box, clearance_models, cleaned_shell, use_fixture
from head_surface import W as BASE_WORK, EYES, optic_manifold, to_mesh, to_mf
from orbit import THETA, cant, ring_mesh, stations_mesh

COLORS = {
    "Ola_Cranium": (51,52,53), "Ola_Nose": (54,37,28),
    "Ola_Ear_Inlay_L": (29,20,16), "Ola_Ear_Inlay_R": (29,20,16),
    "Ola_Insert_Cam": (20,20,21), "Ola_Insert_ToF": (20,20,21),
    "Ola_Iris_Cam": (171,110,53), "Ola_Iris_ToF": (171,110,53),
}
DIRS = ((0.,1.,0.), (0.,-1.,0.), (0.,0.,1.), (0.,0.,-1.))

def load(name):
    return to_mf(trimesh.load_mesh(WORK/(name+".stl")))

def axial_hull(solid, first, last, margin):
    return mf.Manifold.batch_hull([solid.translate((dx, margin*y, margin*z))
                                  for dx in (first, last) for _,y,z in DIRS])

def cable_space():
    # Only the intersections named by the new face's first pose check.
    # Bring the actual CSI lane into the pitch-frame at each source pose.
    from head_checks import POSES
    from neck_shroud import pitch, source, yaw
    lane=box((-211.,-45.,161.),(55.,106.,49.))
    parts=[]
    for y,p in POSES:
        for route in ("move","park"):
            sampled=pitch(yaw(source(f"CSI_{route}_{y}_{p}"),-y),-p)^lane
            if sampled.volume()>0.:
                parts.append(sampled.minkowski_sum(box((-.64,-.64,-.64),(1.28,1.28,1.28))))
    return mf.Manifold.batch_boolean(parts,mf.OpType.Add)

def tof_lead():
    data=json.loads((BASE_WORK/"interfaces/side-occupied.json").read_text())
    radius=1.15
    spans=[]
    for edge in data["D21_ToF_Lead_Prototype"]["edge_points"]:
        for a,b in zip(edge,edge[1:]):
            spans.append(mf.Manifold.batch_hull(
                [box(np.asarray(v)-radius,(2.*radius,)*3) for v in (a,b)]))
    return mf.Manifold.batch_boolean(spans,mf.OpType.Add)

def build_mask(study, outer, hardware, csi):

    old = to_mf(use_fixture("D21_Face"))
    rear = to_mf(use_fixture("D19D_PitchBack"))
    aft_lip, _ = old.split_by_plane((1,0,0), -175.)
    aft, front = study.split_by_plane((1,0,0), -169.1)
    high_ears=box((-169.1,46.,207.),(4.85,42.,42.))+box((-169.1,-88.,207.),(4.85,42.,42.))
    lower = old ^ box((-194.,-90.,77.),(32.5,180.,25.5))
    preserved_seats = [old ^ box((-186., y, 150.5), (10.6,62.6,9.)) ^ outer for y in (28.4,-91.)]
    front -= box((-190.,-92.,74.),(21.,184.,25.))
    front -= box((-181.25,-67.,98.8),(12.2,53.,33.0))
    # Original supported cheek returns over the lower access seam.
    returns=[]
    for side in (-1.,1.):
        points=[]
        for x, y, low, high, top_y in ((-183.,57.,109.,125.,66.),
                                       (-180.,57.,105.8,130.,68.),
                                       (-166.,57.,105.8,130.,68.),
                                       (-161.15,57.,107.2,124.5,63.)):
            points.extend((x,side*(y+i),low) for i in (-1.25,1.25))
            points.extend((x,side*(top_y+i),high) for i in (-1.25,1.25))
        returns.append(mf.Manifold.hull_points(np.asarray(points)))
    skin = mf.Manifold.batch_boolean(
        [front, aft_lip, lower, aft ^ high_ears, *returns, *preserved_seats], mf.OpType.Add)
    aft_relief = rear ^ box((-175.05,-89.,84.),(37.,178.,132.))
    skin -= mf.Manifold.batch_boolean([aft_relief]+[
        aft_relief.translate(v) for v in ((-.19,0,0),(.19,0,0),(0,.14,0),
                                         (0,-.14,0),(0,0,.14),(0,0,-.14))], mf.OpType.Add)
    lip = rear ^ (box((-166.2,54.9,104.5),(5.5,10.2,16.8))+
                  box((-166.2,-59.6,105.),(5.5,5.,6.))+
                  box((-166.2,73.3,151.9),(5.5,3.3,6.1)))
    skin -= lip.minkowski_sum(box((-.14,-.20,-.20),(5.45,.40,.40)))
    for name in ("D21_Camera_OEM", "D21_ToF"):
        skin -= mf.Manifold.batch_hull([hardware[name],hardware[name].translate((40.,0.,0.))])
    skin -= hardware["D21_Carrier"].minkowski_sum(box((-.03,-.03,-.03),(7.6,.06,.06)))
    skin -= box((-178.12,-40.0,150.29),(2.5,12.0,1.29))
    for y,z in ((73.,145.),(-70.,170.)):
        bit=mf.Manifold.cylinder(13.,1.17,1.17,28).rotate((0,90.,0)).translate((-174.6,y,z))
        skin -= bit
    for n in ("D22_Back_R_Nut","D22_Back_R_NutWasher"):
        skin-=axial_hull(hardware[n],-.05,2.3,.16)
    for n in ("D22_Back_L_Nut","D22_Back_L_NutWasher"):
        # The back of the positive-Y washer bears at its source X plane.
        skin-=axial_hull(hardware[n],-.20,0.,.15)
    skin-=hardware["D22_Root_R_NutWasher"].translate((0,.025,0))
    skin-=csi
    return skin

def orbital_patch(eye, extra=0., *, portrait_lid=False):
    # Closed, slightly drafted perimeter. Externally it leaves a deep
    # upper lid and only a narrow dark edge along the lower cheek.
    t=np.linspace(0.,2.*np.pi,160,endpoint=False)
    sin,cos=np.sin(t),np.cos(t)
    upper=np.clip(sin,0.,1.)
    height=16.6+9.45*upper**.63 if portrait_lid else 16.6+11.0*upper**.60
    span=25.45+3.2*upper+1.0*cos if portrait_lid else 25.7+3.6*upper+1.0*cos
    medial=1.72 if portrait_lid else 2.8
    surfaces=[]
    for x,draft in ((-255.,1.1),(-230.,.4),(-200.0,0.)):
        u=(span+extra+draft)*cos-medial*upper**2
        z=142.+(height+extra+draft)*sin+.031*u
        surfaces.append(np.column_stack((x+.13*u,eye[2]+np.sign(eye[2])*u,z)))
    return mf.Manifold.hull_points(np.vstack(surfaces))

def portrait_cant(radius):
    slope = np.interp(radius, (12.9, 13.7, 15., 17., 19.6), (.061, .098, .148, .215, .272))
    offset = slope * radius * np.cos(THETA)
    stop = np.interp(radius, (13., 16., 19.6), (.55, 1.45, 3.85))
    return np.where(offset > 0., stop * np.tanh(offset / stop), offset)


def pupil_components(eye, *, portrait_cup=False):
    # Each item is one closed revolved profile with the same angular
    # samples. The amber narrows into the dark center at a rounded edge.
    profile=[(17.61,-222.77),(17.78,-222.99),(18.86,-223.52),
             (19.46,-223.53),(19.62,-223.30),(19.62,-222.33),
             (19.40,-222.19),(18.16,-221.78),(17.61,-221.64)]
    curve = portrait_cant if portrait_cup else cant
    iris = stations_mesh([(r,x+curve(r)) for r,x in profile],eye) if portrait_cup else ring_mesh(profile,eye)
    rear=eye[1]-.38
    dy=eye[4]+(eye[1]-rear)*np.tan(np.deg2rad(eye[6]))+.88
    dz=eye[5]+(eye[1]-rear)*np.tan(np.deg2rad(eye[7]))+.88
    ry=np.maximum(.001,abs(np.cos(THETA)))
    rz=np.maximum(.001,abs(np.sin(THETA)))
    r=np.minimum(dy/ry,dz/rz)+.27
    rows=[(d,x+curve(d)) for d,x in (
        (13.66,-222.36),(14.05,-222.05),(16.05,-222.21),(17.38,-222.29),
        (17.55,-221.39),(17.69,-221.38),(19.55,-222.02),(19.76,-222.05),(19.91,-222.86),
        (20.36,-223.18),(20.75,-222.59),(21.12,-221.31),(21.22,-220.04))]
    lower_lid=np.clip(-np.sin(THETA),0.,1.)**2
    rows=[(d-(.66*lower_lid if d>20.3 else 0.),x) for d,x in rows]
    rows.extend([(r+1.45,rear),(r,rear)])
    for weight in (.70,.38):
        rows.append((13.66*(1.-weight)+weight*r,
                     (-222.36+curve(13.66))*(1.-weight)+weight*rear))
    return iris,stations_mesh(rows,eye)

def eyes(skin,hardware,*,portrait_lid=False,portrait_cup=False,pupil_shape=None):
    make_pupil=pupil_components if pupil_shape is None else pupil_shape
    pieces={}
    for eye,device in zip(EYES,("D21_Camera_OEM","D21_ToF")):
        name=eye[0]
        iris,cup=make_pupil(eye,portrait_cup=portrait_cup)
        actual=hardware[device]
        iris=iris-actual-optic_manifold(eye,.50)
        accent=skin^orbital_patch(eye,portrait_lid=portrait_lid)
        accent-=axial_hull(iris,-13.,.10,.12)
        plug=(cup+accent)-actual-optic_manifold(eye,.56)
        if name=="ToF":
            plug-=tof_lead().minkowski_sum(box((-.25,-.25,-.25),(.50,.50,.50)))
        prefix="D21_CAM_primary_" if name=="Cam" else "D21_TOF_primary_"
        for fastener,screw in hardware.items():
            if fastener.startswith(prefix) and "_fullM2" in fastener:
                plug-=axial_hull(screw,-.25,24.,.24)
        receiver=orbital_patch(eye,.17,portrait_lid=portrait_lid).translate((.17,0.,0.))
        skin=skin-receiver-axial_hull(cup+iris,-20.,.19,.18)-optic_manifold(eye,.55)
        pieces["Ola_Insert_"+name]=cleaned_shell(plug,name+" insert")
        pieces["Ola_Iris_"+name]=cleaned_shell(iris,name+" iris")
    return skin,pieces

def nose(skin):
    feature=load("Nose-sculpt")
    peg=mf.Manifold.cylinder(7.0,2.72,2.85,56).rotate((0,90,0)).translate((-245.8,0.,111.2))
    nose=feature+peg
    for eye in EYES:
        nose-=optic_manifold(eye,.56)
    skin-=axial_hull(nose,-18.,.19,.17)
    return skin,cleaned_shell(nose,"nose")

def build():
    hardware=clearance_models()
    csi=cable_space()
    shell=build_mask(load("Cranium-sculpt"),load("Cranium-outer"),hardware,csi)
    shell,inserts=eyes(shell,hardware)
    shell,tip=nose(shell)
    pieces={"Ola_Cranium":cleaned_shell(shell,"face"),"Ola_Nose":tip,**inserts}
    for tag in ("L","R"):
        inlay=load("Inlay-"+tag)
        pieces["Ola_Ear_Inlay_"+tag]=cleaned_shell(inlay-pieces["Ola_Cranium"]-csi,"ear "+tag)
    rows={}
    for name,shape in pieces.items():
        assert shape.volume()>5.,name
        m=to_mesh(shape.set_tolerance(.006).simplify(.018))
        if m.body_count>1:
            details=sorted(m.split(only_watertight=False),key=lambda q:abs(q.volume),reverse=True)
            print(name,"tessellation islands",[(round(q.volume,6),q.bounds.round(2).tolist()) for q in details[:8]],flush=True)
            assert all(abs(q.volume)<.5 for q in details[1:]),name
            m=details[0]
        assert m.body_count==1,name
        m.export(WORK/(name+".stl"))
        rows[name]={"triangles":len(m.faces),"bounds_mm":m.bounds.round(4).tolist(),
                    "volume_mm3":round(shape.volume(),3)}
    (WORK/"final-visual-objects.json").write_text(json.dumps(COLORS))
    (WORK/"parts.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(rows,flush=True)

if __name__=="__main__":
    build()
