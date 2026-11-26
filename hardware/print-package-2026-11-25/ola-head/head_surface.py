"""Design the whole Ola study shell in the mounted robot's millimetre frame."""
from pathlib import Path
from tempfile import gettempdir
from hashlib import sha256
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
import manifold3d as mf

HERE=Path(__file__).resolve().parent
W=Path(gettempdir())/"robot-cat-ola-head"
PIN="4d6055c15a85bcb78fdad51276cf4aec04fba1c269b3a499b05f2e881ae0794e"
F=HERE.parent/"s0-keyless/mounted/whole-cat25-s0-mounted.FCStd"
EYES=(("Cam",-219.,40.,142.,4.25,4.25,51.,33.5),
      ("ToF",-218.4,-40.,142.,4.10,2.40,27.75,30.5))
# Z, forward X, aft X, breadth at that section. The lower cranium
# projects smoothly into the snout, and the rear has its own rounded sweep.
SKULL=np.array([
    [81,-209,-185,15],[86,-226,-173,31],[93,-236,-161,46],
    [103,-248,-150,57],[114,-246,-143,65],[126,-228,-138,72],
    [141,-226,-135,78],[154,-227,-135,80],[169,-228,-136,80],
    [178,-225,-138,76],[188,-220,-143,69],
    [197,-213,-148,57],[205,-205,-155,43],[210,-195,-163,24],
    [213,-184,-172,6],[214,-178.2,-177.7,.35]])
# Z, center X, center |Y|, front-to-back half-depth, transverse half-width.
# The root is inside the lateral crown. Above it the ear sweeps rearward.
EAR=np.array([
    [176,-189,57,15,12],[191,-190,59,22,22],[206,-189,61,21,23],
    [219,-185,63,18,19],[230,-182,65,13,14],
    [241,-179,67,8,9],[247,-175,68,4.5,5.1],[250,-174,68,1.7,1.8]])

def pin(f):
    return sha256(f.read_bytes()).hexdigest()

def interpolate(stations,z):
    return PchipInterpolator(stations[:,0],stations[:,1:],axis=0)(
        np.clip(z,stations[0,0],stations[-1,0]))

def ellipse(x,y,z,centre,radii):
    a,b,c=centre
    p,q,r=radii
    return (np.sqrt(((x-a)/p)**2+((y-b)/q)**2+((z-c)/r)**2)-1.)*min(radii)

def blend(a,b,k):
    h=np.maximum(k-np.abs(a-b),0.)/k
    return np.minimum(a,b)-.25*k*h*h

def envelope(x,y,z):
    a,b,w=np.moveaxis(interpolate(SKULL,z),-1,0)
    c=(a+b)*.5
    r=(b-a)*.5
    d=(np.sqrt(((x-c)/r)**2+(y/w)**2)-1.)*np.minimum(w,r)
    d=np.maximum(d,np.maximum(z-SKULL[-1,0],SKULL[0,0]-z))
    # The muzzle and jaw are one skin surface. These smooth joins add no
    # removable seam, and blend both lobes into the temples.
    d=blend(d,ellipse(x,y,z,(-222.,0.,137.),(17.5,11.8,31.0)),6.5)
    d=blend(d,ellipse(x,y,z,(-229.5,0.,94.5),(13.4,35.,11.3)),6.5)
    for side in (-1.,1.):
        d=blend(d,ellipse(x,y,z,(-235.,side*19.5,106.5),(16.1,25.,14.5)),6.1)
    seam=ellipse(x,y,z,(-254.,0.,101.6),(9.9,2.6,13.6))
    d=np.maximum(d,-seam)
    cx,cy,rx,ry=np.moveaxis(interpolate(EAR,z),-1,0)
    lobe=(np.sqrt(((x-cx)/rx)**2+((np.abs(y)-cy)/ry)**2)-1.)*np.minimum(rx,ry)
    lobe=np.maximum(lobe,np.maximum(EAR[0,0]-z,z-EAR[-1,0]))
    return blend(d,lobe,7.4)

def ear_bowl(x,y,z,inner=0.):
    # Each front pocket follows the whole swept ear, widening towards
    # the loaded root. This is a real concave surface cut from the lump.
    cx,cy,rx,ry=np.moveaxis(interpolate(EAR,z),-1,0)
    low=192.+inner
    hi=247.-inner
    cross=(np.abs(y)-cy)/np.maximum(.6,ry*(.77-inner*.025))
    close=np.sqrt(np.maximum(0.,1.-((np.abs(y)-cy)/ry)**2))
    ledge=cx-rx*close+np.minimum(8.6,rx*.86)-inner*.7
    oval=(np.sqrt(cross**2+((z-(low+hi)*.5)/((hi-low)*.54))**2)-1.)*np.minimum(21.,ry)
    return -blend(-oval,ledge-x,1.6)

def lens(x,y,z,f,margin=.6):
    name,px,py,pz,hy,hz,ay,az=f
    dep=np.maximum(0.,px-x)
    h=hy+dep*np.tan(np.deg2rad(ay))+margin
    v=hz+dep*np.tan(np.deg2rad(az))+margin
    return np.maximum.reduce(np.broadcast_arrays(abs(y-py)-h,abs(z-pz)-v,x-(px+.17)))

def eye_seat(x,y,z,f):
    zy=np.sqrt((y-f[2])**2+((z-f[3])*1.04)**2)
    # Recess opens into the cheek, deepening towards a short hidden seat.
    rr=np.interp(x,[-279,-247,-237,-232,-229,-225.10,-223.67],
                   [25.1,25.1,24.5,22.1,20.,16.88,16.68])
    return np.maximum(zy-rr,x+223.67)

def mesh_sdf(ranges,operation,step=.79):
    axes=[np.arange(lo,hi+step*.1,step,dtype=np.float32) for lo,hi in ranges]
    x,y,z=axes[0][:,None,None],axes[1][None,:,None],axes[2][None,None,:]
    v=np.asarray(operation(x,y,z),dtype=np.float32)
    img=vtk.vtkImageData()
    img.SetDimensions(*v.shape)
    img.SetOrigin(*(float(a[0]) for a in axes))
    img.SetSpacing(step,step,step)
    img.GetPointData().SetScalars(numpy_to_vtk(v.ravel(order="F"),deep=True))
    iso=vtk.vtkFlyingEdges3D()
    iso.SetInputData(img)
    iso.SetValue(0,0.)
    iso.ComputeNormalsOff()
    iso.Update()
    poly=iso.GetOutput()
    points=vtk_to_numpy(poly.GetPoints().GetData())
    faces=vtk_to_numpy(poly.GetPolys().GetConnectivityArray()).reshape(-1,3)
    result=trimesh.Trimesh(vertices=points,faces=faces,process=False)
    if result.volume<0.:
        result.invert()
    if result.body_count!=1:
        sections=sorted(result.split(only_watertight=False),key=lambda s: abs(s.volume),reverse=True)
        print("isosurface components",[(s.volume,s.bounds.tolist()) for s in sections],flush=True)
        assert all(abs(s.volume)<32. for s in sections[1:]), [s.volume for s in sections]
        result=sections[0]
    assert result.is_volume,(result.is_volume,result.body_count,result.volume)
    return result

def skin(x,y,z):
    core=envelope(x,y,z)
    outer=-blend(-core,ear_bowl(x,y,z),1.05)
    # Nominal wall, plus a generous normal-free hollow for the rough
    # kinematic proposal. Bearing shelves are in the next CAD operation.
    overlap=np.maximum(0.,1.-((x+173.5)/12.)**2)
    overlap=overlap*np.maximum(0.,1.-((z-130.)/31.)**2)*np.clip((abs(y)-47.)/13.,0.,1.)
    inner=np.maximum(core+3.05+5.2*overlap,-ear_bowl(x-3.25,y,z,-2.4))
    # Rear aperture surrounds the actual pitch-axis installation; its
    # end remains open in this surface study so all unclosed space shows.
    rear=np.maximum.reduce(np.broadcast_arrays(
        -x-160.,(np.sqrt((y/52.)**2+((z-144)/47.)**2)-1.)*43.))
    material=np.maximum.reduce(np.broadcast_arrays(outer,-inner,-rear))
    for f in EYES:
        dy,dz=y-f[2],z-f[3]
        cup=ellipse(x,y,z,(-223.88,f[2],f[3]),(6.0,23.5,23.5))
        cup=np.maximum(cup,x+221.35)
        material=blend(material,cup,3.4)
        material=np.maximum(material,-eye_seat(x,y,z,f))
        material=np.maximum(material,-lens(x,y,z,f))
    return material

def to_mf(m):
    result=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
    assert result.status()==mf.Error.NoError
    return result

def to_mesh(shape):
    packed=shape.to_mesh64()
    mesh=trimesh.Trimesh(vertices=packed.vert_properties[:,:3],faces=packed.tri_verts,process=False)
    assert mesh.is_volume,shape.status()
    return mesh

def optic_manifold(f,margin,axial_lip=.17):
    n,x,y,z,hy,hz,ay,az=f
    frame=[]
    for p in (x+axial_lip,-283.):
        dy,dz=np.asarray((hy,hz))+margin+max(0.,x-p)*np.tan(np.deg2rad((ay,az)))
        frame.extend((p,y+i,z+j) for i in (-dy,dy) for j in (-dz,dz))
    return mf.Manifold.hull_points(np.asarray(frame,dtype=float))

def ring(x,y,z,outer,inner,depth):
    r=mf.Manifold.cylinder(depth,outer,outer,96)
    if inner:
        r-=mf.Manifold.cylinder(depth+.10,inner,inner,96).translate((0,0,-.05))
    return r.rotate((0,90.,0)).translate((x,y,z))

def nose():
    # Rounded triangle that seats with its longest edge across the two
    # pads. The outer surfaces fall into a soft single tip below the ridge.
    def field(x,y,z):
        dz=z-114.25
        triangle=np.maximum(dz-4.55,-dz*.91+np.abs(y)*1.16-6.65)
        ext=np.sqrt(np.maximum(0.,1.-((dz-1.8)/8.)**2))
        front=-250.3-8.4*ext
        back=-244.5
        return -blend(-triangle,-np.maximum(front-x,x-back),2.7)
    left=("mirror",-219.,-40.,142.,4.25,4.25,51.,33.5)
    return to_mesh(to_mf(mesh_sdf(((-264,-240),(-14,14),(105,125)),field,.34))-
                   optic_manifold(EYES[0],.62)-optic_manifold(left,.62))

def run():
    assert pin(F)==PIN
    W.mkdir(exist_ok=True)
    nose_part=nose()
    body=mesh_sdf(((-270,-123),(-91,91),(74,256)),skin)
    parts={"Ola_Cranium_Study":body,"Ola_Nose_Study":nose_part}
    for f in EYES:
        name,x,y,z,*_=f
        parts["Ola_Iris_"+name]=to_mesh(ring(-225.04,y,z,16.28,15.08,1.35)-optic_manifold(f,.62))
        disk=ring(-224.99,y,z,14.94,0.,1.30)
        near=x-.33
        black=mf.Manifold.cylinder(near+224.0,14.0,11.3,96).rotate((0,90.,0)).translate((-224.0,y,z))
        disk=(disk+black)-optic_manifold(f,.62)
        parts["Ola_Insert_"+name]=to_mesh(disk)
    cap=mesh_sdf(((-270,-123),(-91,91),(74,256)),envelope)
    cap.export(W/"Ola_Outer_Tool.stl")
    summary={}
    for n,m in parts.items():
        m.export(W/(n+".stl"))
        summary[n]={"bounds":m.bounds.round(4).tolist(),"raw_volume_mm3":float(m.volume),
                    "facets":len(m.faces)}
    (W/"rough-geometry.json").write_text(json.dumps(summary,indent=2)+chr(10),encoding="utf-8")
    print(summary,flush=True)

if __name__=="__main__":
    run()
