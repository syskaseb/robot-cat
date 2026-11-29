"""Isolated native insert in the original lights, plus true local nostril sections."""
from pathlib import Path
import sys,json,zipfile
from xml.etree import ElementTree as ET
import numpy as np,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from mesh_core import readmesh
from stok import TO_LOCAL,CENTER

def run(pkg,base,after,out):
    code=(pkg/'konstrukcja/render_native.py').read_text(encoding='utf8')
    context=dict(vtk=vtk,np=np,numpy_to_vtk=numpy_to_vtk,numpy_to_vtkIdTypeArray=numpy_to_vtkIdTypeArray)
    board=Image.new('RGB',(1118,720),'#f4f1ea');d=ImageDraw.Draw(board)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    def label(x,y,s,bold=False):d.text((x,y),s,font=title if bold else font,fill='#23363c')
    label(14,8,'Wkładka wyjęta z maski · rzeczywisty kolor, wspólne lampy i skala',True)
    data={}
    for i,(name,folder,native) in enumerate([('I8',base,pkg/'iteracje/08-gotowosc-montazu/Glowa-Oli-I8.FCStd'),('I9',after,out/'Glowa-Oli-I9.FCStd')]):
        a=np.load(folder/'Nos.npz')
        with zipfile.ZipFile(native) as arch:
            node=ET.fromstring(arch.read('GuiDocument.xml'))
            path=node.find(".//ViewProvider[@name='Nos']//Property[@name='ShapeAppearance']/MaterialList").get('file')
            color=np.array(list(arch.read(path)[9:12][::-1]))
        exec(code[code.index('ren=vtk.vtkRenderer()'):code.index('def material(')],context)
        ren,win=context['ren'],context['win']
        context['actor'](a['v'],a['f'],color)
        exec(code[code.index('def lamp('):code.index('anchors={}')],context)
        cam=ren.GetActiveCamera();center=np.array([-300.,0,155.8]);win.SetSize(320,220)
        data[name]={'RGB':color.tolist(),'przekroje':{}}
        for j,(pose,light) in enumerate([([-1.,0,0],0),([-.8,-.58,.155],0),([-.8,-.58,.155],1)]):
            if light:
                context['keylamp'].SetPosition(-430,-600,370);context['keylamp'].SetIntensity(1.35)
                context['fill'].SetIntensity(.35);context['back'].SetIntensity(.23)
            cam.SetFocalPoint(*center);cam.SetPosition(*(center+850*np.array(pose)));cam.SetViewUp(0,0,1)
            cam.SetParallelScale(14.8);ren.ResetCameraClippingRange();win.Render()
            cap=vtk.vtkWindowToImageFilter();cap.SetInput(win);cap.ReadFrontBufferOff();cap.Update()
            im=Image.fromarray(vtk_to_numpy(cap.GetOutput().GetPointData().GetScalars()).reshape(220,320,-1)[::-1,:,:3].copy())
            x=55+j*361;y=56+i*270
            board.paste(im,(x,y+25))
            label(x,y,name+' · '+['przód','skos od ToF','ten sam skos · boczne'][j])
        win.Finalize()
        m=readmesh(folder/'Nos.npz').transform(TO_LOCAL)
        for y in [-5.95,5.95]:
            z=np.arange(CENTER-2.2,CENTER+4.81,.1)
            hits=[m.ray_cast([-338,y,h],[-237,y,h])[0]for h in z]
            xs=np.array([h.position[0]for h in hits])
            chord=np.linspace(xs[0],xs[-1],len(xs))
            diff=xs-chord;k=int(np.argmax(diff))
            data[name]['przekroje'][str(y)]=dict(Z=z.tolist(),X=xs.tolist(),normalne=[h.normal for h in hits],
                zaglebienie_od_cieciwy_mm=float(diff[k]),Z_dna=float(z[k]))
    label(22,617,'Przekrój przez oba nozdrza przy Y = ±5,95 mm. Głębokość osiowa od cięciwy między Z = 154,8 i 161,8 mm.')
    s=[data[n]['przekroje']['5.95']['zaglebienie_od_cieciwy_mm']for n in ('I8','I9')]
    label(22,655,f'I8  {s[0]:.2f} mm      I9  {s[1]:.2f} mm',True)
    board.save(out/'Wkladka-I8-I9.png')
    (out/'nozdrza.json').write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
