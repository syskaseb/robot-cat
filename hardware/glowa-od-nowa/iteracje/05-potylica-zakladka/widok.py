"""Quick assembled previews, using each existing native material and face colour."""
from pathlib import Path
import sys,json
import numpy as np,trimesh,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from neck_fit import joint
from inspect_scene import classify
def run(cache,base,variant,out,pkg):
    pkg=Path(r'D:/robot-cat-glowa/hardware/glowa-od-nowa')
    src=(pkg/'konstrukcja/render_native.py').read_text(encoding='utf8')
    env=dict(vtk=vtk,numpy_to_vtk=numpy_to_vtk,numpy_to_vtkIdTypeArray=numpy_to_vtkIdTypeArray,np=np)
    exec(src[src.index('ren=vtk.vtkRenderer()'):src.index('def material(')],env)
    r=env['ren'];win=env['win'];actor=env['actor']
    import zipfile,xml.etree.ElementTree as E
    native=pkg/'iteracje/04-oczodol-poduszka/Glowa-Oli-I4.FCStd'
    actors={};out.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(native) as z:
        for path in sorted(cache.glob('*.npz')):
            n=path.stem
            a=np.load(path);c=a['c']
            if (variant/(n+'.stl')).is_file():
                m=trimesh.load_mesh(variant/(n+'.stl'),process=True);v,f=m.vertices,m.faces
            elif (base/(n+'.npz')).is_file():
                q=np.load(base/(n+'.npz'));v,f=q['v'],q['f']
            else:v,f=a['v'],a['f']
            if n in ('Oko_Cam','Oko_ToF'):
                c=np.frombuffer(z.read('I4_'+n+'_Kolory'),offset=4,dtype=np.uint8).reshape(-1,4)[:,[3,2,1]]
            actor(v,f,c);actors[n]=r.GetActors().GetLastActor()
    exec(src[src.index('def lamp('):src.index('anchors={}')],env)
    names=list(actors);cam=r.GetActiveCamera();ps=env['poses']
    center=np.array([-228.,0.,209.]);win.SetSize(760,740)
    for mode in ('kolor','id'):
        if mode=='id':
            r.SetUseFXAA(False);r.SetBackground(0,0,0)
            for j,(n,a) in enumerate(actors.items(),1):
                a.GetMapper().ScalarVisibilityOff();p=a.GetProperty();p.LightingOff();p.SetAmbient(1.);p.SetDiffuse(0.);p.SetSpecular(0.);p.SetColor(j%256/255,j//256/255,0)
        for yaw,pitch in [(0,0),(-20,10),(20,-10)]:
            for n,a in actors.items():
                g=classify(n)
                if g=='fixed':continue
                R,t=joint(yaw,pitch if g=='pitch' else 0)
                b=vtk.vtkMatrix4x4()
                for i in range(3):
                    for j in range(3):b.SetElement(i,j,R[i,j])
                    b.SetElement(i,3,t[i])
                a.SetUserMatrix(b)
            for name in ('front','skos-tof','skos-kamera','bok-nos-w-lewo','bok-nos-w-prawo','kark'):
                cam.SetFocalPoint(*center);cam.SetPosition(*(center+850*np.asarray(ps[name])));cam.SetViewUp(0,0,1);cam.SetParallelScale(130);r.ResetCameraClippingRange();win.Render()
                tag=f'{yaw}_{pitch}_{name}';snap=vtk.vtkWindowToImageFilter();snap.SetInput(win);snap.ReadFrontBufferOff();snap.Update()
                if mode=='kolor':
                    wr=vtk.vtkPNGWriter();wr.SetInputConnection(snap.GetOutputPort());wr.SetFileName(str(out/(tag+'.png')));wr.Write()
                else:
                    rgb=vtk_to_numpy(snap.GetOutput().GetPointData().GetScalars()).reshape(740,760,-1)[::-1].astype(int)
                    idx=rgb[:,:,0]+256*rgb[:,:,1]-1;counts=np.bincount((idx+1).ravel(),minlength=len(names)+1)
                    np.savez_compressed(out/(tag+'-id.npz'),id=(idx+1).astype('uint16'),names=['tlo']+names)
                    rec={n:int(counts[i+1]) for i,n in enumerate(names) if counts[i+1]>0}
                    (out/(tag+'.json')).write_text(json.dumps(rec))
    win.Finalize()
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
