"""Render the reopened complete assembly or its pitch subassembly, with fixed scene lights.
Identify the foremost real component just inside the projected rear shell silhouette.
"""
from pathlib import Path
import json,sys
import numpy as np,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from PIL import Image
from inspect_scene import classify
from profil import S
def run(pkg,scene,out,changed):
    outdir=out/'widoki';head=out/'glowa';head.mkdir(exist_ok=True)
    code=(pkg/'konstrukcja/render_native.py').read_text(encoding='utf8')
    ctx=dict(vtk=vtk,np=np,numpy_to_vtk=numpy_to_vtk,numpy_to_vtkIdTypeArray=numpy_to_vtkIdTypeArray)
    exec(code[code.index('ren=vtk.vtkRenderer()'):code.index('def material(')],ctx)
    ren,win=ctx['ren'],ctx['win'];objects={}
    records={}
    outdir.mkdir(exist_ok=True)
    for path in sorted(scene.glob('*.npz')):
        if (changed/path.name).exists():path=changed/path.name
        with np.load(path) as a:
            v,f,c=(a[k] for k in ('v','f','c'))
            ctx['actor'](v,f,c)
            records[path.stem]={'faces':len(f),'kolory':len(np.unique(c.reshape(-1,3),axis=0))}
        objects[path.stem]=ren.GetActors().GetLastActor()
    if len(objects)!=421:raise ValueError('Niepełna scena')
    ctx['out']=outdir
    exec(code[code.index('def lamp('):code.index('win.Finalize()')],ctx)
    (outdir/'scena.json').write_text(json.dumps({'obiekty':records,'kotwy_w_obrazie':ctx['anchors'],'kamery':ctx['poses']},indent=1))
    ctx['ren'].RemoveAllLights()
    exec(code[code.index('def lamp('):code.index('anchors={}')],ctx)
    cam=ctx['cam'];poses=ctx['poses'];poses.update(tyl=[1,0,0],profil_prawy=[0,1,0])
    def shot(pose,whole=False):
        side=(900,680) if whole else (760,740);win.SetSize(*side)
        center=np.array([-8.,0,55.] if whole else [-228.,0.,209.])
        cam.SetPosition(*(center+850*np.asarray(pose)));cam.SetFocalPoint(*center)
        cam.SetViewUp(*((-1,0,0) if pose==poses['gora'] else (0,0,1)))
        cam.SetParallelScale(300 if whole else 130);ren.ResetCameraClippingRange();win.Render()
        cap=vtk.vtkWindowToImageFilter();cap.SetInput(win);cap.ReadFrontBufferOff();cap.Update()
        return Image.fromarray(vtk_to_numpy(cap.GetOutput().GetPointData().GetScalars()).reshape(side[1],side[0],-1)[::-1,:,:3].copy())
    for name in ('tyl','gora','bok-nos-w-lewo','bok-nos-w-prawo','front','skos-tof','skos-kamera'):
        shot(poses[name],True).save(outdir/('robot-'+name+'.png'))
    for n,actor in objects.items():actor.SetVisibility(classify(n)=='pitch')
    for name in ('front','bok-planszy','bok-nos-w-lewo','bok-nos-w-prawo','skos-tof','skos-kamera','kark','tyl','gora'):
        shot(poses[name]).save(head/(name+'.png'))
    win.Finalize()
    from pierwsza import run as first_hit
    first_hit(scene,changed,out)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
