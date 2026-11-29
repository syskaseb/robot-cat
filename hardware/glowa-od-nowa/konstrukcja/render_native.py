"""FreeCAD Python + VTK. Reopen the deliverable. Use its native locations, visible
objects, mesh materials and ordered BRep face colours (including the Pololu STEP)."""
from pathlib import Path
import sys,json,zipfile
from xml.etree import ElementTree as ET
import numpy as np,vtk,FreeCAD as A
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from PIL import Image,ImageDraw,ImageFont
model,out,ref=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
par=json.loads((ref/'wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
srcimg=Image.open(ref/'oryginal-plansza.png').convert('RGB')
doc=A.openDocument(str(model));archive=zipfile.ZipFile(model)
root=ET.fromstring(archive.read('GuiDocument.xml'))
ren=vtk.vtkRenderer();ren.SetBackground(.942,.934,.916);ren.SetUseFXAA(True)
win=vtk.vtkRenderWindow();win.SetOffScreenRendering(True);win.SetShowWindow(False);win.SetMultiSamples(0);win.AddRenderer(ren)
def actor(v,f,col):
    pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(v,dtype='f'),deep=True))
    f=np.asarray(f,dtype=np.int64).reshape(-1,3);cell=vtk.vtkCellArray()
    cell.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(f)+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(f.ravel(),deep=True))
    pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cell)
    if col.ndim==2:pd.GetCellData().SetScalars(numpy_to_vtk(np.ascontiguousarray(col,dtype='uint8'),deep=True))
    norm=vtk.vtkPolyDataNormals();norm.SetInputData(pd);norm.SetFeatureAngle(42);norm.ConsistencyOff();norm.AutoOrientNormalsOff()
    mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(norm.GetOutputPort())
    if col.ndim==2:mp.SetScalarModeToUseCellData();mp.SetColorModeToDirectScalars()
    act=vtk.vtkActor();act.SetMapper(mp);pr=act.GetProperty();pr.SetInterpolationToPhong();pr.SetAmbient(.36);pr.SetDiffuse(.86);pr.SetSpecular(.12);pr.SetSpecularPower(19.)
    if col.ndim==1:pr.SetColor(*np.clip(col.astype(float)/255,0,1))
    ren.AddActor(act)
def material(node):
    tag=node.find(".//Property[@name='ShapeAppearance']/MaterialList")
    if tag is None:tag=next((p for p in node.iter('MaterialList') if p.get('file')),None)
    if tag is None:return np.array([[75,76,76]],dtype=np.uint8)
    b=archive.read(tag.get('file'));count=int.from_bytes(b[:4],'little')
    if not count:return np.array([[75,76,76]],dtype=np.uint8)
    return np.frombuffer(b,offset=4,count=count*24,dtype='uint8').reshape(-1,24)[:,[7,6,5]]
def points(v):return np.array([tuple(p) for p in v],dtype='f')
records={}
cache=Path(sys.argv[4]) if len(sys.argv)>4 else None
if cache:cache.mkdir(exist_ok=True,parents=True)
for node in root.iter('ViewProvider'):
    visible=node.find(".//Property[@name='Visibility']/Bool")
    if visible is None or visible.get('value') not in ('true','1'):continue
    n=node.get('name');o=doc.getObject(n)
    if not o:continue
    c=material(node)
    if 'Mesh' in o.PropertiesList:
        v,f=o.Mesh.Topology;vv=points(v);ff=np.asarray(f,dtype='i');cc=c[0]
        coloring=node.find(".//Property[@name='Coloring']/Bool")
        if coloring is not None and coloring.get('value') in ('true','1'):
            colors=next((p for p in o.PropertiesList if o.getTypeIdOfProperty(p)=='App::PropertyColorList'),None)
            if colors:
                values=np.asarray(getattr(o,colors))
                if len(values)!=len(ff):raise ValueError((n,'liczba kolorów powierzchni',len(values),len(ff)))
                cc=np.rint(values[:,:3]*255).astype('uint8')
                c=np.unique(cc,axis=0)
    elif 'Shape' in o.PropertiesList and not o.Shape.isNull():
        sh=o.Shape
        if len(c)>1 and np.any(c!=c[0]) and len(c)==len(sh.Faces):
            vs=[];fs=[];cs=[];offset=0
            for face,col in zip(sh.Faces,c):
                v,f=face.tessellate(.27)
                if not f:continue
                vs.append(points(v));fs.append(np.asarray(f,dtype='i')+offset)
                cs.append(np.full((len(f),3),col,dtype='uint8'));offset+=len(v)
            if not fs:continue
            vv=np.concatenate(vs);ff=np.concatenate(fs);cc=np.concatenate(cs)
        else:
            v,f=sh.tessellate(.27);vv=points(v);ff=np.asarray(f,dtype='i');cc=c[0]
    else:continue
    if not len(ff):continue
    if cache:np.savez_compressed(cache/(n+'.npz'),v=vv,f=ff,c=cc)
    actor(vv,ff,cc);records[n]={'faces':len(ff),'kolory':len(np.unique(c,axis=0))}
print('visible objects',len(records),'facets',sum(a['faces'] for a in records.values()),flush=True)
def lamp(position,intensity):
    l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.PositionalOff();l.SetPosition(*position);l.SetFocalPoint(-190,0,175);l.SetIntensity(intensity);ren.AddLight(l);return l
keylamp=lamp((-540,-345,515),1.05);fill=lamp((-405,430,380),.64);back=lamp((165,100,425),.31)
cam=ren.GetActiveCamera();cam.ParallelProjectionOn()
poses={'front':[-1,0,0],'skos-tof':[-.80,-.58,.155],'skos-kamera':[-.80,.58,.155],'bok-nos-w-lewo':[0,-1,0],'bok-nos-w-prawo':[0,1,0],'bok-planszy':[-.29,-.953,.07],'gora':[-.001,0,1],'kark':[.90,-.35,.16],'caly-kot':[-.66,-.705,.26]}
anchors={};SF=80/21;SS=SF*34.75/33.5;scale=130.
for light in ['neutralne','boczne']:
    if light=='boczne':
        keylamp.SetPosition(-430,-600,370);keylamp.SetIntensity(1.35);fill.SetIntensity(.35);back.SetIntensity(.23)
    for n,pose in poses.items():
        if light=='boczne' and n not in ('front','skos-tof','skos-kamera'):continue
        whole=n=='caly-kot';center=np.array([-8.,0.,55.] if whole else [-228.,0.,209.]);dim=(1200,900) if whole else (760,740)
        win.SetSize(*dim);cam.SetFocalPoint(*center);cam.SetPosition(*(center+850*np.array(pose)));cam.SetViewUp(*((-1,0,0) if n=='gora' else (0,0,1)))
        cam.SetParallelScale(300 if whole else scale);ren.ResetCameraClippingRange();win.Render()
        y=0 if n=='front' else -40.;ren.SetWorldPoint(-255.85,y,190.,1.);ren.WorldToDisplay();ix,iy,_=ren.GetDisplayPoint();anchors[n]=[ix,dim[1]-iy]
        snap=vtk.vtkWindowToImageFilter();snap.SetInput(win);snap.ReadFrontBufferOff();snap.Update()
        png=vtk.vtkPNGWriter();png.SetInputConnection(snap.GetOutputPort());png.SetFileName(str(out/(('' if light=='neutralne' else 'boczne-')+n+'.png')));png.Write()
win.Finalize();archive.close();A.closeDocument(doc.Name)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
def board(names,path):
    b=Image.new('RGB',(3*410,2*412),'#eeeae4');p=ImageDraw.Draw(b)
    for i,(n,label) in enumerate(names):
        x=i%3*410;y=i//3*412;p.text((x+9,y+5),label,font=font,fill='#2c3032')
        if n.startswith('ref-'):
            k=n[4:];im=srcimg.crop(par[k]['kadr_xyxy']);coef=(SF if k=='front' else SS)*740/(2*scale)
            mid=np.array([29.5,39] if k=='front' else [24,41]);aim=np.asarray(anchors['front' if k=='front' else 'bok-planszy'])
            canvas=Image.new('RGB',(760,740),im.getpixel((0,0)));canvas.paste(im.resize((round(im.width*coef),round(im.height*coef)),Image.Resampling.NEAREST),tuple(np.rint(aim-coef*(mid+.5)).astype(int)));im=canvas
        else:im=Image.open(out/(n+'.png')).convert('RGB')
        im.thumbnail((408,374),Image.Resampling.LANCZOS);b.paste(im,(x+(410-im.width)//2,y+32))
    b.save(out/path)
board([('ref-front','Ola · front'),('front','CAD · front'),('skos-kamera','CAD · od strony kamery'),('ref-bok','Ola · rysunek boczny'),('bok-planszy','CAD · lekki skos jak na planszy'),('bok-nos-w-lewo','CAD · profil, nos w lewo')],'Ola-i-CAD.png')
board([('front','Światło neutralne · front'),('skos-tof','Skos od ToF'),('skos-kamera','Skos od kamery'),('boczne-front','Światło boczne · front'),('boczne-skos-tof','Skos od ToF'),('boczne-skos-kamera','Skos od kamery')],'oba-swiatla.png')
(out/'scena.json').write_text(json.dumps({'obiekty':records,'kamery':poses,'kotwy_w_obrazie':anchors,'skala_kamery':scale},indent=2),encoding='utf8')
print('rendered',out,flush=True)
