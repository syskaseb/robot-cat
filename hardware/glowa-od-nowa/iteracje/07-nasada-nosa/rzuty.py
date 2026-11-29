"""Orthographic views of the native visible assembly and the same head lifted out for inspection."""
from pathlib import Path
import ast,json,sys
import numpy as np,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from inspect_scene import classify
POSES=[('Przód',[-1,0,0]),('Skos od ToF',[-.80,-.58,.155]),('Skos od kamery',[-.80,.58,.155]),('Profil · nos w lewo',[0,-1,0]),('Profil · nos w prawo',[0,1,0]),('Tył',[1,0,0]),('Góra',[0,0,1]),('Spód',[0,0,-1]),('Z poziomu oczu',[-1,-.17,0])]
def run(pkg,scene,out):
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(True);win.SetShowWindow(False);win.SetMultiSamples(0)
    ren=vtk.vtkRenderer();ren.SetBackground(.942,.934,.916);ren.SetUseFXAA(True);win.AddRenderer(ren)
    # Share exactly the native renderer's material, triangle normals and lamps.
    ctx=dict(np=np,vtk=vtk,ren=ren,numpy_to_vtk=numpy_to_vtk,numpy_to_vtkIdTypeArray=numpy_to_vtkIdTypeArray)
    tree=ast.parse((pkg/'konstrukcja/render_native.py').read_text(encoding='utf8'))
    for fn in ('actor','lamp'):
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==fn)
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<native-renderer>','exec'),ctx)
    records={};bounds={}
    for p in sorted(scene.glob('*.npz')):
        with np.load(p) as q:
            ctx['actor'](q['v'],q['f'],q['c']);act=ren.GetActors().GetLastActor()
            records[p.stem]=act;bounds[p.stem]=np.array(act.GetBounds()).reshape(3,2)
    for position,intensity in [((-540,-345,515),1.05),((-405,430,380),.64),((165,100,425),.31)]:ctx['lamp'](position,intensity)
    cam=ren.GetActiveCamera();cam.ParallelProjectionOn()
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',20);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    wanted={n for n in records if classify(n)=='pitch'}
    # Show the head as carried by the pitch joint. The fixed collar belongs to the complete robot.
    params={}
    for tag,names in [('glowa',wanted),('kot',set(records))]:
        for n,act in records.items():act.SetVisibility(n in names)
        box=np.stack([bounds[n]for n in names]);lo=box[:,:,0].min(0);hi=box[:,:,1].max(0)
        center=(lo+hi)/2
        corners=np.array(np.meshgrid(*zip(lo,hi),indexing='ij')).reshape(3,-1).T-center
        scales=[]
        for _,view in POSES:
            view=np.asarray(view)/np.linalg.norm(view);up0=[-1,0,0] if abs(view[2])>.99 else [0,0,1]
            horiz=np.cross(up0,view);horiz/=np.linalg.norm(horiz);up=np.cross(view,horiz)
            scales.append(max(abs(corners@up).max(),abs(corners@horiz).max()*360/440))
        scale=max(scales)*1.045
        sheet=Image.new('RGB',(1340,1196),'#f5f2ec');d=ImageDraw.Draw(sheet)
        d.text((12,8),'I7 · '+('Sama ruchoma głowa z optyką i jarzmem' if tag=='glowa' else 'Kompletny kot')+' · neutralna pozycja, stałe oświetlenie',font=font,fill='#193138')
        for j,(label,view) in enumerate(POSES):
            v=np.array(view)/np.linalg.norm(view);win.SetSize(660,540);cam.SetFocalPoint(*center);cam.SetPosition(*(center+1100*v));cam.SetViewUp(*([-1,0,0] if abs(v[2])>.99 else [0,0,1]))
            cam.SetParallelScale(scale);ren.ResetCameraClippingRange();win.Render()
            im=vtk.vtkWindowToImageFilter();im.SetInput(win);im.ReadFrontBufferOff();im.Update()
            pixels=vtk_to_numpy(im.GetOutput().GetPointData().GetScalars()).reshape(540,660,-1)[::-1].copy()
            pic=Image.fromarray(pixels[:,:,:3]).resize((440,360),Image.Resampling.LANCZOS)
            x=7+445*(j%3);y=42+384*(j//3)
            sheet.paste(pic,(x,y+22));d.text((x,y),label,font=small,fill='#203039')
        sheet.save(out/(tag+'-dziewiec-rzutow.png'))
        params[tag]={'elementy':len(names),'srodek':center.tolist(),'polwysokosc_mm':scale,'nazwy':sorted(names)}
    params['kamery']=dict(POSES);(out/'kamery.json').write_text(json.dumps(params,indent=1,ensure_ascii=False),encoding='utf8')
    win.Finalize()
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
