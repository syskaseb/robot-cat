"""Topology-preserving sampling of the internal cavity when its tip closes."""
import numpy as np,vtk,manifold3d as mf
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def cavity(f,origin,step):
    data=np.ascontiguousarray(f,dtype='f')
    img=vtk.vtkImageData();img.SetDimensions(data.shape[::-1]);img.SetOrigin(*origin);img.SetSpacing(step,step,step)
    img.GetPointData().SetScalars(numpy_to_vtk(data.ravel(),deep=False))
    mc=vtk.vtkMarchingCubes();mc.SetInputData(img);mc.SetValue(0,.019);mc.ComputeNormalsOff();mc.ComputeGradientsOff();mc.Update()
    dec=vtk.vtkDecimatePro();dec.SetInputConnection(mc.GetOutputPort());dec.SetTargetReduction(.36);dec.PreserveTopologyOn();dec.BoundaryVertexDeletionOff();dec.SplittingOff();dec.Update()
    for poly in (dec.GetOutput(),mc.GetOutput()):
        p=vtk_to_numpy(poly.GetPoints().GetData());tri=vtk_to_numpy(poly.GetPolys().GetConnectivityArray()).reshape(-1,3)
        v,ind=np.unique(p,axis=0,return_inverse=True);tri=ind[tri];tri=tri[(tri!=np.roll(tri,1,axis=1)).all(1)]
        m=mf.Manifold(mf.Mesh(v.astype('f'),tri.astype('uint32')))
        if m.status()==mf.Error.NoError and not m.is_empty():
            if m.volume()<0:m=mf.Manifold(mf.Mesh(v.astype('f'),tri[:,::-1].copy().astype('uint32')))
            return m
    raise ValueError('Topologia powierzchni wewnętrznej')
