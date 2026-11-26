"""Extend the removable fixed fore fairing into a rounded neck socket.

The external transition ends inside the original skin all around the aft
and lateral perimeter. A backed, sloping front return faces the moving
sleeve. All coordinates are in the installed robot frame.
"""
import json
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter,maximum_filter
from scipy.interpolate import RegularGridInterpolator, PchipInterpolator
from scipy.spatial.transform import Rotation
import manifold3d as mf
import trimesh
import vtk
from vtk.util.numpy_support import vtk_to_numpy
from head_surface import W,HERE,to_mf,to_mesh,pin
from head_checks import poly
from collar import ray_surface,pitch_eave
from neck_contour import hit
from neck_shroud import source,arch,yaw,closed_grid
from assemble_head import box,use_fixture

STEP=.80
ORIGIN=np.array([-174.,-104.,139.])
DIMS=(170,261,119)

def selected_print(name):
    data=json.loads((HERE.parent/'evidence/body-print-index.json').read_text())
    def find(n):
        if isinstance(n,dict):
            if n.get('source_name')==name:return n
            for v in n.values():
                r=find(v)
                if r:return r
        if isinstance(n,list):
            for v in n:
                r=find(v)
                if r:return r
    row=find(data)
    f=HERE.parent/row['file']
    assert pin(f)==row['sha256']
    m=trimesh.load_mesh(f)
    m.vertices=Rotation.from_quat(row['rotation_xyzw']).inv().apply(m.vertices-row['translate_mm'])
    return to_mf(m)

def raster(shape):
    m=to_mesh(shape)
    converter=vtk.vtkPolyDataToImageStencil()
    converter.SetInputData(poly(m.vertices,m.faces))
    converter.SetOutputOrigin(*ORIGIN)
    converter.SetOutputSpacing(STEP,STEP,STEP)
    converter.SetOutputWholeExtent(0,DIMS[0]-1,0,DIMS[1]-1,0,DIMS[2]-1)
    stencil=vtk.vtkImageStencilToImage()
    stencil.SetInputConnection(converter.GetOutputPort())
    stencil.SetInsideValue(1)
    stencil.SetOutsideValue(0)
    stencil.SetOutputScalarTypeToUnsignedChar()
    stencil.Update()
    return vtk_to_numpy(stencil.GetOutput().GetPointData().GetScalars()).reshape(DIMS,order='F').astype(bool)

def smoothstep(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def head_sweep(back):
    # Envelope of the aft skull in 3 mm lateral strips. Pitches are
    # exact rotations of all section vertices; convex hulls include
    # the chords between one-degree samples.
    tools=[]
    for y in np.arange(-78.,78.,3.):
        sl=back^box((-179.,y,134.),(99.,3.04,100.))
        if sl.volume()<.002:continue
        pts=to_mesh(sl).vertices-np.array([-159.,0.,121.])
        poses=[Rotation.from_euler('y',a,degrees=True).apply(pts)+[-159.,0.,121.]
               for a in np.arange(-10.,10.01,1.)]
        tools.append(mf.Manifold.hull_points(np.vstack(poses)))
    pitched=mf.Manifold.batch_boolean(tools,mf.OpType.Add).simplify(.045)
    envelope=np.zeros(DIMS,dtype=bool)
    for a in range(-20,21):
        envelope |= raster(yaw(pitched,a))
    # Lateral sample travel <0.85 mm; grid half diagonal <0.70 mm.
    # Extra material clearance follows the actual 2-axis swept shell.
    sdf=distance_transform_edt(~envelope,sampling=STEP)-distance_transform_edt(envelope,sampling=STEP)
    return gaussian_filter(sdf,.75)

def side_return(fixed):
    # Side wing on the four-tab stationary panel, outside the swept
    # skull and the real factory servo lead. It comes off with the
    # fairing before work on the shaft, carrier or servo.
    body=ray_surface(to_mesh(fixed))
    stations=[118.,120.,123.,126.,132.,144.,152.,158.,165.,171.,176.]
    leading=PchipInterpolator(stations,[-142.,-152.,-162.,-166.8,-169.2,-170.,-168.5,-164.2,-155.,-142.,-127.])
    nu,nv=85,74
    pts=[]
    for inner in (0.,1.):
        for v in np.linspace(0.,1.,nv):
            z=118.+58.*v
            begin=float(leading(z))
            end=-105.2-.0009*(z-149.)**2
            for u in np.linspace(0.,1.,nu):
                x=begin+u*(end-begin)
                _,p=hit(body,(x,-125.,z),(x,-60.,z))
                # A longer transition merges into the original curved
                # flank. At the rear edge both skins lie within the panel.
                inherited=p[1] if p[1]<-60. else -103.
                transition=smoothstep((x+134.)/25.)
                flank=-102.55+.0021*(z-146.)**2+.017*(-x-145.)
                y=(1.-transition)*flank+transition*(inherited+.68)
                # Sink the two terminal edges into the existing skin.
                roll=(1.-smoothstep(u/.068))*.80
                y+=roll+inner*(2.45-.55*roll)
                pts.append((x,y,z))
    wing=closed_grid(pts,nu,nv)
    if wing.volume()<0.:
        m=wing.to_mesh64()
        wing=to_mf(trimesh.Trimesh(m.vert_properties[:,:3],m.tri_verts[:,::-1]))
    # The lower fixed shroud is removed independently from below.
    low=source('D24_FrontLowerShroud') ^ box((-175.,-115.,109.),(76.,38.,24.))
    tool=low.minkowski_sum(box((-1.2,-1.2,-1.2),(2.4,2.4,2.4)))
    # The clearance cut completely separates the small lower aft corner.
    # Retain only material connected to the mounted fairing.
    pieces=(wing-tool).decompose()
    attached=[p for p in pieces if (p^fixed).volume()>.01]
    assert len(attached)==1
    return attached[0]

def make_root(back,sleeve):
    fixed=selected_print('D24_ForeSkin')
    static=source('H19_FrontFrame_Print')
    head_distance=head_sweep(back)
    mask=raster(static)
    for d in range(-20,21):
        mask|=raster(yaw(sleeve,d))
    # The front return passes outside and above the entire swept skull.
    # Its inner surface is open downwards. A height envelope also gives
    # a vertical removal path with the pitching head already installed.
    mask |= head_distance<1.75
    altitude=np.where(mask.any(axis=2),ORIGIN[2]+STEP*(DIMS[2]-1-mask[:,:,::-1].argmax(axis=2)),147.)
    # Follow a rolling upper envelope rather than the sharp last occupied
    # voxel. This yields one continuous fairing across the centreline.
    safe=gaussian_filter(maximum_filter(altitude,size=7),1.5)+1.70
    # Smooth the exterior over the rectangular stock yaw shoulder. A
    # slope-limited majorant spans its trailing edge instead of reproducing
    # the vertical lip or the individual rotational raster stations.
    fair=safe.copy()
    for _ in range(48):
        fair=np.maximum(fair,maximum_filter(fair,size=3,mode="nearest")-.41)
    fair=gaussian_filter(fair,3.5)
    xx,yy=[ORIGIN[i]+STEP*np.arange(DIMS[i]) for i in range(2)]
    safe_z=RegularGridInterpolator((xx,yy),safe)
    fair_z=RegularGridInterpolator((xx,yy),fair)
    ref=ray_surface(to_mesh(fixed))
    # The shell/ear swept rear boundary extends farthest at |Y|=70..78
    # when pitch and yaw are both positive in magnitude. The station
    # curve follows the aft limits sampled over all heights of this collar.
    front_limit=PchipInterpolator([0.,16.,30.,38.,45.,54.,63.,72.,79.,86.,93.],
                    [-117.5,-118.5,-120.8,-123.3,-125.5,-126.5,-125.2,-123.7,-123.6,-127.,-130.])
    nt,ns=149,68
    samples=[]
    for y in np.linspace(-93.,93.,nt):
        # Locate the edge of the original skin for the current section.
        present=[(x,hit(ref,(x,y,220.),(x,y,158.))[1][2])
                 for x in np.arange(-148.,-40.,1.)]
        roof=[(x,z) for x,z in present if z>158.]
        assert roof, y
        start,zstart=roof[0]
        end=-42.-.0058*y*y
        outer=smoothstep((abs(y)-76.)/15.)
        front=(1.-outer)*float(front_limit(abs(y)))+outer*(start+1.3)
        stripe=[]
        for s in np.linspace(0.,1.,ns):
            x=front+(end-front)*s
            _,p=hit(ref,(x,y,220.),(x,y,153.))
            existing=p[2] if p[2]>153. else zstart
            blend=(1.-smoothstep((s-.49)/.51))*(1.-outer)
            crown=min(213.6,211.2-.315*(x+127.)-19.*(abs(y)/84.)**4.3)
            target=existing-.48+blend*(crown-existing+.48)
            limit=float(safe_z((x,y)))
            # A rounded, backed return is thickest at the forward lip.
            # Base material already carries its original attachment seats.
            wrap=smoothstep((abs(y)-44.)/23.)
            desired=2.65+(4.4+16.*wrap)*(1.-smoothstep(s/.38))*(1.-outer)
            tangency=smoothstep(s/.15)
            roll=1.15*(1.-tangency)
            ztop=target-roll
            if blend>.001:
                # Smooth maximum with the required inner height. The
                # runout remains differentiable at the two shoulders.
                lower=float(fair_z((x,y)))+2.65
                soft=max(lower,ztop)+max(0.,2.6-abs(lower-ztop))**2/10.4
                runout=(1.-outer)*smoothstep((1.-s)/.31)
                ztop+=runout*(soft-ztop)
            bottom=max(ztop-desired,limit)
            bottom=min(bottom,ztop-1.25)
            stripe.append((x,y,ztop,bottom))
        samples.append(stripe)
    grid=np.asarray(samples).transpose(1,0,2)
    # Remove fine station marks on the convex visible face. Preserve the
    # original perimeter registration and the checked interior clearance.
    top=grid[:,:,2]
    inside=grid[:,:,3]
    smooth=gaussian_filter(top,(2.0,2.4),mode="nearest")
    weight=smoothstep(np.linspace(0.,1.,ns)/.07)*(1.-smoothstep((np.linspace(0.,1.,ns)-.88)/.12))
    mid=weight[:,None]*(1.-smoothstep((np.abs(grid[:,:,1])-76.)/15.))
    grid[:,:,2]=np.maximum(inside+1.20,top+mid*(smooth-top))
    pts=np.vstack((grid[:,:,[0,1,2]].reshape(-1,3),grid[:,:,[0,1,3]].reshape(-1,3)))
    side=side_return(fixed)
    print('Fixed left return bond mm3',(side^fixed).volume(),flush=True)
    root=closed_grid(pts,nt,ns)+side
    # Attach the full root to the fore fairing with its four original integral spring tabs.
    common=(root^fixed).volume()
    out=fixed+root
    connected=sorted(out.decompose(),key=lambda v:-v.volume())
    print("root stations",[(round(s.volume()),s.bounding_box()) for s in connected],flush=True)
    assert common>75.
    assert len(connected)==1
    print('Fixed collar interface mm3',common,'connected additional mm3',connected[0].volume()-fixed.volume(),flush=True)
    to_mesh(connected[0]-fixed).export(W/'Astra_fixed_root_only.stl')
    return connected[0]

if __name__=='__main__':
    back=to_mf(use_fixture('D19D_PitchBack'))+pitch_eave()
    sleeve=selected_print('E19_UpperYawCover')+arch()
    fixed=make_root(back,sleeve)
    to_mesh(fixed).export(W/'Astra_fixed_assembled.stl')
