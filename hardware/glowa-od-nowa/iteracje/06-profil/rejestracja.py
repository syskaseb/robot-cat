"""Locate the visible bounds of the nearer physical eye insert for each orthographic camera."""
from pathlib import Path
import sys,json
import numpy as np,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from profil import parts,S
POSES=((0,0),(12,0),(17,0),(17,4),(22,6))
def run(base,trial,out):
    px=.125;side=672
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(True);win.SetShowWindow(False);win.SetMultiSamples(0);win.SetSize(side,side)
    ren=vtk.vtkRenderer();win.AddRenderer(ren)
    result={}
    for n,(v,f) in parts(trial,base).items():
        pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(v,dtype='f'),deep=True))
        cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,len(f)*3+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(np.ascontiguousarray(f,dtype=np.int64).ravel(),deep=True))
        mesh=vtk.vtkPolyData();mesh.SetPoints(pts);mesh.SetPolys(cells)
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(mesh);actor=vtk.vtkActor();actor.SetMapper(mapper)
        prop=actor.GetProperty();prop.LightingOff();prop.SetColor(*((1,1,1) if n=='Oko_ToF' else (0,0,0)));ren.AddActor(actor)
    c=ren.GetActiveCamera();c.ParallelProjectionOn();c.SetParallelScale(px*side/2);origin=np.array([-255.85,-40.,190.])
    for yaw,pitch in POSES:
        a,p=np.radians([yaw,pitch]);v=np.array([-np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
        c.SetPosition(*(origin+500*v));c.SetFocalPoint(*origin);c.SetViewUp(0,0,1);ren.ResetCameraClippingRange();win.Render()
        im=vtk.vtkWindowToImageFilter();im.SetInput(win);im.ReadFrontBufferOff();im.Update()
        arr=vtk_to_numpy(im.GetOutput().GetPointData().GetScalars()).reshape(side,side,-1)[::-1]
        ys,xs=np.where(arr[:,:,0]>100);bbox=np.array([xs.min(),ys.min(),xs.max(),ys.max()])
        mid=(bbox[:2]+bbox[2:]+1)/2
        result[f'{yaw}_{pitch}']={'bbox':bbox.tolist(),'kotwa':(np.array([24.,41.])-(mid-side/2)*px/S).tolist(),'mm_px_bufora':px}
    win.Finalize();out.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
