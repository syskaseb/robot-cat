"""Yaw-carried overcap with a swept front eave under the pitching skull."""
import numpy as np
import trimesh
import manifold3d as mf
from head_surface import W, to_mesh,to_mf
from assemble_head import box,use_fixture

def arch():
    # Smooth transverse arches. The rear edge follows the circular yaw
    # path so exposed area changes little as the cap moves over the deck.
    nt,ns=113,36
    points=[]
    for side in (0.,1.):
        for s in np.linspace(0,1,ns):
            for angle in np.linspace(-1.49,1.49,nt):
                sn,cs=np.sin(angle),np.cos(angle)
                y=65.6*sn
                radii=(84.0,83.7,81.,77.,71.2,66.7,61.0,54.0,48.0)
                radius=np.interp(abs(y),(0.,15.,30.,40.,50.,55.,60.,65.,69.),radii)-side*2.20
                phi=np.deg2rad(3.+2.2*np.clip((abs(y)-43.)/15.,0.,1.)*(1.-s)+s*(37.-9.5*np.clip((abs(y)-28.)/17.,0.,1.)))
                # A rounded saddle opening clears the high arc of the complete CSI.
                relief=21.*np.exp(-(y/25.)**4)
                phi+=np.deg2rad(relief*(1.-s))
                x=-159.+radius*np.sin(phi)
                z=121.+radius*np.cos(phi)
                points.append((x,y,z))
    raw=closed_grid(points,nt,ns)
    # The extended sides overlap the fixed neck from a profile view.
    # Relieve their inner trailing corners over the complete frame sweep.
    # At radius <=100 mm the largest between-sample travel is 1.10 mm.
    frame=source('H19_FrontFrame_Print') ^ box((-171.,-88.,161.),(91.,176.,52.))
    frame=frame.minkowski_sum(box((-2.20,-2.20,-2.20),(4.40,4.40,4.40)))
    sweep=mf.Manifold.batch_boolean([yaw(frame,a) for a in np.linspace(-20.,20.,33)],mf.OpType.Add)
    return raw-sweep

def closed_grid(points,nt,ns):
    faces=[]
    def quad(a,b,c,d):
        faces.extend(((a,b,c),(a,c,d)))
    k=nt*ns
    for j in range(ns-1):
        for i in range(nt-1):
            a=j*nt+i
            quad(a,a+nt,a+nt+1,a+1)
            quad(k+a,k+a+1,k+a+nt+1,k+a+nt)
        a=j*nt
        quad(a,k+a,k+a+nt,a+nt)
        a+=nt-1
        quad(a,a+nt,k+a+nt,k+a)
    for i in range(nt-1):
        quad(i,i+1,k+i+1,k+i)
        a=k-nt+i
        quad(a,k+a,k+a+1,a+1)
    return to_mf(trimesh.Trimesh(points,faces))

def source(n):
    return to_mf(trimesh.load_mesh(W/'interfaces'/(n+'.stl')))

def yaw(s,d):
    return s.translate((130.,0.,-127.)).rotate((0.,0.,d)).translate((-130.,0.,127.))

def pitch(s,d):
    return s.translate((159.,0.,-121.)).rotate((0.,d,0.)).translate((-159.,0.,121.))

def neck_set():
    from scipy.spatial.transform import Rotation
    import json
    from head_surface import HERE,pin
    index=json.loads((HERE.parent/'evidence/body-print-index.json').read_text())
    def find_rows(obj):
        if isinstance(obj,dict):
            if 'source_name' in obj: yield obj
            for el in obj.values(): yield from find_rows(el)
        elif isinstance(obj,list):
            for el in obj: yield from find_rows(el)
    row=next(r for r in find_rows(index) if r["source_name"]=="E19_UpperYawCover")
    path=HERE.parent/row['file']
    assert pin(path)==row['sha256']
    cover=trimesh.load_mesh(path)
    cover.vertices=Rotation.from_quat(row['rotation_xyzw']).inv().apply(cover.vertices-row['translate_mm'])
    sleeve=arch()
    to_mesh(sleeve).export(W/'Astra_neck_arch.stl')
    from collar import pitch_eave
    from fixed_neck import make_root
    back=to_mf(use_fixture("D19D_PitchBack"))+pitch_eave()
    complete=to_mf(cover)+sleeve
    root=make_root(back,complete)
    return {"Ola_Neck_Sleeve":complete,"Ola_Pitchback":back,"Ola_Fore_Collar":root}
