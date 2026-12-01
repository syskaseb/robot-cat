"""One fixed-light orbit of the visible head assembly, opened from the selected native."""
import ast,sys
from pathlib import Path
from vtk.util.numpy_support import vtk_to_numpy
core=Path(sys.argv.pop(1))
code=core.read_text(encoding='utf8').split('poses={')[0]
groups=(core.parent/'inspect_scene.py').read_text(encoding='utf8')
node=next(n for n in ast.parse(groups).body if isinstance(n,ast.FunctionDef) and n.name=='classify')
code=code.replace('records={}',ast.get_source_segment(groups,node)+'\nrecords={}').replace('if not o:continue',"if not o or classify(n)=='fixed':continue")
exec(compile(code,str(core),'exec'))
width,height=470,490
win.SetSize(width,height);center=np.array([-207.,0.,245.])
cam.SetFocalPoint(*center);cam.SetViewUp(0,0,1);cam.SetParallelScale(99.)
sheet=Image.new('RGB',(6*235,4*195),'white')
for i in range(24):
    ang=np.radians(15*i)
    d=np.array([-np.cos(ang),np.sin(ang),.14]);cam.SetPosition(*(center+850*d));ren.ResetCameraClippingRange();win.Render()
    buf=vtk.vtkWindowToImageFilter();buf.SetInput(win);buf.ReadFrontBufferOff();buf.SetInputBufferTypeToRGB();buf.Update()
    a=vtk_to_numpy(buf.GetOutput().GetPointData().GetScalars()).reshape(height,width,3)[::-1]
    frame=Image.fromarray(a).crop((0,100,width,445)).resize((235,172),Image.Resampling.LANCZOS)
    px=235*(i%6);py=195*(i//6);sheet.paste(frame,(px,py));ImageDraw.Draw(sheet).text((px+6,py+174),f'{i*15}°',fill='black')
sheet.save(out/'obieg-uszu.png');win.Finalize();archive.close();A.closeDocument(doc.Name)
