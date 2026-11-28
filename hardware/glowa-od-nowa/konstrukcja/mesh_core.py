from pathlib import Path
import numpy as np
import vtk,trimesh,manifold3d as mf
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
M=mf.Manifold

def contour(field,origin,step,level=0,reduce=.80):
    img=vtk.vtkImageData(); img.SetDimensions(field.shape[::-1]);img.SetOrigin(*origin);img.SetSpacing(step,step,step)
    img.GetPointData().SetScalars(numpy_to_vtk(np.ascontiguousarray(field,dtype=np.float32).ravel(),deep=False))
    mc=vtk.vtkFlyingEdges3D();mc.SetInputData(img);mc.SetValue(0,level);mc.ComputeNormalsOff();mc.Update()
    dec=vtk.vtkQuadricDecimation();dec.SetInputConnection(mc.GetOutputPort());dec.SetTargetReduction(reduce);dec.VolumePreservationOn();dec.Update()
    pd=dec.GetOutput();v=vtk_to_numpy(pd.GetPoints().GetData()).copy()
    f=vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1,3).copy()
    return clean(v,f)
def clean(v,f):
    mesh=trimesh.Trimesh(v,f,process=True)
    f=mesh.faces
    mesh.update_faces((f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]));mesh.remove_unreferenced_vertices()
    if mesh.volume<0:mesh.invert()
    m=mf.Manifold(mf.Mesh(np.array(mesh.vertices,dtype=np.float32),np.array(mesh.faces,dtype=np.uint32)))
    if m.status()!=mf.Error.NoError:raise ValueError(str(m.status()))
    return m
def readmesh(file):
    if file.suffix=='.npz':
        a=np.load(file);return clean(a['v'],a['f'])
    m=trimesh.load_mesh(file,process=True);return clean(m.vertices,m.faces)
def export(s,path):
    if s.status()!=mf.Error.NoError or s.is_empty():raise ValueError((path,str(s.status())))
    a=s.to_mesh();m=trimesh.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False)
    m.merge_vertices()
    f=m.faces
    m.update_faces((f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]))
    m.remove_unreferenced_vertices()
    if not m.is_watertight or not m.is_winding_consistent:raise ValueError(('closed STL',path))
    m.export(path)
def box(lo,hi):
    return M.cube((np.asarray(hi)-lo).tolist()).translate(lo)
def cylx(x0,x1,r,y,z,r1=None):
    return M.cylinder(x1-x0,r,r if r1 is None else r1,96).rotate([0,90,0]).translate([x0,y,z])
