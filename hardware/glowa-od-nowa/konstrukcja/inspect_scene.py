"""Matched native-material diagnostics. Diagnostic replacement only accepts actual world STL."""
from pathlib import Path
import sys,json
import numpy as np,trimesh,vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from PIL import Image,ImageDraw,ImageFont
from neck_fit import joint
from layout_parts import placements

def classify(n):
    moving=n in ('Maska','Potylica','Jarzmo','Nos','Oko_Cam','Oko_ToF','Rygiel_nosa') or n.startswith(('PITCH_SHAFT','PITCH_CROSSPIN','PITCH_REAL_HORN','PITCH_ROTATING','PITCH_HORN','PITCH_INNER','PITCH_FACTORY','PITCH_ORIGINAL','D21_CAM_primary','D21_TOF_primary','D22_Root_','D22_Back_')) or n in ('D21_ToF','D21_Camera_OEM')
    yaw=n in ('Oslona_Yaw','D19D_YawSaddle','MG92B_Head_pitch') or n.startswith(('PITCH_FIXED','PITCH_REAL_REMOVABLE','PITCH_SADDLE','PITCH_SOURCE_EAR','PITCH_BEARING_CAP','Pitch688','YAW_ROTATING','YAW_HORN','YAW_FACTORY','YAW_SHAFT'))
    return 'pitch' if moving else 'yaw' if yaw else 'fixed'

def run(cache,out,changed=None,pose=(0,0)):
    out.mkdir(parents=True,exist_ok=True)
    r=vtk.vtkRenderer();r.SetBackground(.942,.934,.916);r.SetUseFXAA(True)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(True);win.SetShowWindow(False);win.SetMultiSamples(0);win.AddRenderer(r);win.SetSize(760,740)
    poses={'front':[-1,0,0],'lewy':[0,-1,0],'prawy':[0,1,0],'kark':[.90,-.35,.16],'skos':[-.80,-.58,.155],'przeciwskos':[-.80,.58,.155]}
    def light(pos,intensity):
        l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.PositionalOff();l.SetPosition(*pos);l.SetFocalPoint(-190,0,175);l.SetIntensity(intensity);r.AddLight(l)
    light((-540,-345,515),1.05);light((-405,430,380),.64);light((165,100,425),.31)
    cams=r.GetActiveCamera();cams.ParallelProjectionOn()
    ids={};props={};head=set()
    for path in sorted(cache.glob('*.npz')):
        n=path.stem
        if changed and n=='Ola_Fore_Collar' and (changed/'Kolnierz_staly.stl').exists():n='Kolnierz_staly'
        with np.load(path) as d:v=d['v'];f=d['f'];col=d['c']
        if changed and (changed/(n+'.stl')).exists():
            m=trimesh.load_mesh(changed/(n+'.stl'),process=True);v=m.vertices;f=m.faces
        group=classify(n)
        # Mirror native renderer's triangle topology, normals and lighting.
        pp=vtk.vtkPoints();pp.SetData(numpy_to_vtk(np.ascontiguousarray(v,dtype='f'),deep=True))
        cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(f)+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(np.ascontiguousarray(f,dtype=np.int64).ravel(),deep=True))
        pd=vtk.vtkPolyData();pd.SetPoints(pp);pd.SetPolys(cells)
        if col.ndim==2:pd.GetCellData().SetScalars(numpy_to_vtk(np.ascontiguousarray(col,dtype='uint8'),deep=True))
        norms=vtk.vtkPolyDataNormals();norms.SetInputData(pd);norms.SetFeatureAngle(42);norms.ConsistencyOff();norms.AutoOrientNormalsOff()
        mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(norms.GetOutputPort())
        a=vtk.vtkActor();a.SetMapper(mp);pr=a.GetProperty();pr.SetInterpolationToPhong();pr.SetAmbient(.36);pr.SetDiffuse(.86);pr.SetSpecular(.12);pr.SetSpecularPower(19.)
        if col.ndim==2:mp.SetScalarModeToUseCellData();mp.SetColorModeToDirectScalars()
        else:pr.SetColor(*np.clip(col.astype(float)/255,0,1))
        co=classify(n)
        if pose!=(0,0) and co!='fixed':
            rot,t=joint(pose[0],pose[1] if co=='pitch' else 0)
            matrix=vtk.vtkMatrix4x4()
            for ii in range(3):
                for jj in range(3):matrix.SetElement(ii,jj,float(rot[ii,jj]))
                matrix.SetElement(ii,3,float(t[ii]))
            a.SetUserMatrix(matrix)
        r.AddActor(a);ids[a.GetAddressAsString('')]=n;props[n]=a
        if group=='pitch':head.add(n)
    picks={}; analysis={}
    for name,direction in poses.items():
        ctr=np.array([-228.,0.,209.]);cams.SetFocalPoint(*ctr);cams.SetViewUp(0,0,1);cams.SetPosition(*(ctr+850*np.array(direction)));cams.SetParallelScale(130.)
        for label in (['calosc','glowa','glowa-z-tuleja'] if name=='lewy' else ['calosc']):
            for n,a in props.items():a.SetVisibility(label=='calosc' or n in head or label=='glowa-z-tuleja' and classify(n)=='yaw')
            r.ResetCameraClippingRange();win.Render()
            w=vtk.vtkWindowToImageFilter();w.SetInput(win);w.ReadFrontBufferOff();w.Update();png=vtk.vtkPNGWriter();png.SetInputConnection(w.GetOutputPort());png.SetFileName(str(out/(name+'-'+label+'.png')));png.Write()
            if name in ('lewy','skos','front'):
                p=vtk.vtkCellPicker();p.SetTolerance(.00005);rows=[]
                for x,y in ([(670,517),(686,552),(677,630),(644,606),(646,671),(523,685),(465,682),(741,530)] if name=='skos' else [(256,711),(317,704),(546,696),(563,610),(350,215)] if name=='front' else [(712,310),(616,345),(636,370),(507,475),(580,455),(474,507),(475,580),(564,648),(595,652),(669,383)]):
                    p.Pick(x,739-y,0,r);a=p.GetActor();rows.append(dict(px=[x,y],obiekt=ids.get(a.GetAddressAsString('')) if a else None,XYZ=np.round(p.GetPickPosition(),2).tolist() if a else None))
                picks[name+'-'+label]=rows
    # Exact colour-ID diagnostic from the same depth buffer and placements.
    # Separate from the user-facing native-material views.
    from vtk.util.numpy_support import vtk_to_numpy
    names=list(props);r.SetUseFXAA(False);r.SetBackground(0.,0.,0.)
    for i,n in enumerate(names):
        a=props[n];a.SetVisibility(True);a.GetMapper().ScalarVisibilityOff()
        a.GetProperty().LightingOff();a.GetProperty().SetAmbient(1.);a.GetProperty().SetDiffuse(0.);a.GetProperty().SetSpecular(0.);j=i+1;a.GetProperty().SetColor((j%256)/255,((j//256)%256)/255,0.)
    for label,direction in poses.items():
        ctr=np.array([-228.,0.,209.]);cams.SetFocalPoint(*ctr);cams.SetPosition(*(ctr+850*np.array(direction)));cams.SetViewUp(0,0,1);cams.SetParallelScale(130.)
        r.ResetCameraClippingRange();win.Render();w=vtk.vtkWindowToImageFilter();w.SetInput(win);w.ReadFrontBufferOff();w.Update()
        im=vtk_to_numpy(w.GetOutput().GetPointData().GetScalars()).reshape(740,760,-1)[::-1].astype(np.int32)
        tags=im[:,:,0]+256*im[:,:,1]
        np.savez_compressed(out/(label+'-ID.npz'),id=tags.astype('uint16'),names=np.asarray(['tlo']+names))
        coordinates={'skos':[(670,517),(686,552),(677,630),(644,606),(646,671),(523,685),(465,682),(741,530)],'front':[(256,711),(317,704),(546,696),(563,610),(350,215)],'lewy':[(565,653),(657,612),(476,505),(680,320)]}.get(label,[])
        analysis[label]=[[x,y,(['tlo']+names)[tags[y,x]]] for x,y in coordinates]
    (out/'etykiety.json').write_text(json.dumps(analysis,indent=2),encoding='utf8')
    win.Finalize()
    (out/'pierwsze-trafienia.json').write_text(json.dumps(picks,indent=2),encoding='utf8')
    b=Image.new('RGB',(1200,452),'#eeebe7');pen=ImageDraw.Draw(b);ft=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    for i,(n,t) in enumerate([('glowa','Część związana z osią pitch'),('glowa-z-tuleja','Z tuleją obracającą się w yaw'),('calosc','Całe złożenie, szyja neutralna')]):
        im=Image.open(out/('lewy-'+n+'.png'));im.thumbnail((400,410));b.paste(im,(i*400,37));pen.text((400*i+7,5),t,font=ft,fill='#222930')
    b.save(out/'kark-izolacja.png')
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None,tuple(map(int,sys.argv[4:6])) if len(sys.argv)>4 else (0,0))
