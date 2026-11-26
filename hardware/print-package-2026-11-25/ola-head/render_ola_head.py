"""Native-model views with only the declared old external prints substituted."""
from pathlib import Path
from tempfile import gettempdir
from hashlib import sha256
import json,sys
import numpy as np
import trimesh
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from PIL import Image,ImageOps,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
W=Path(gettempdir())/"robot-cat-ola-head"
SOURCE=W if (W/"baseline-scene.npz").is_file() else Path(gettempdir())/"robot-cat-realistic-muzzle"
REFERENCE=HERE.parents[1]/"reference/appearance/ola-cat-reference.jpg"
REPLACED=("D21_Face","D21_Ear_L","D21_Ear_R","D21_Ear_Inset_L","D21_Ear_Inset_R",
          "D21_Nose","D21_Rim_Cam","D21_Rim_ToF","D21_Insert_Cam","D21_Insert_ToF","D19D_PitchBack")
COLORS={"Ola_Cranium_Study":(53,55,59),"Ola_Nose_Study":(65,48,40),
        "Ola_Iris_Cam":(204,150,69),"Ola_Iris_ToF":(204,150,69),
        "Ola_Insert_Cam":(21,22,24),"Ola_Insert_ToF":(21,22,24)}
THREE=((-1.,1.04,.44),(0,0,1))
PHOTO={"profil":((0,1,0),(0,0,1)),"przod":((-1,0,0),(0,0,1)),"skos":THREE}
EIGHT={"front":((-1,0,0),(0,0,1)),"rear":((1,0,0),(0,0,1)),
       "right":((0,1,0),(0,0,1)),"left":((0,-1,0),(0,0,1)),
       "top":((0,0,1),(-1,0,0)),"bottom":((0,0,-1),(-1,0,0)),
       "front-three-quarter":THREE,"rear-three-quarter":((1,.90,.51),(0,0,1))}

def render_info(version):
    if version=="native":
        native=np.load(W/"native-final-scene.npz")
        return native["verts"],native["faces"],native["colors"]
    actual=np.load(SOURCE/"baseline-scene.npz")
    lookup={n:int(i) for i,n in json.loads((SOURCE/"baseline-scene-names.json").read_text()).items()}
    keep=np.ones(len(actual["faces"]),dtype=bool)
    if version!="old":
        retired=REPLACED if version=="rough" else REPLACED[:-1]
        if version=="final": retired=tuple(retired)+("E19_UpperYawCover","D19D_PitchBack","D24_ForeSkin")
        keep &= ~np.isin(actual["ids"],[lookup[n] for n in retired])
    source=actual["verts"]
    faces=[actual["faces"][keep]]
    colors=[actual["colors"][keep]]
    points=[source]
    offset=len(source)
    if version!="old":
        name_to_color=COLORS
        manifest=W/"final-visual-objects.json"
        if version=="final":
            name_to_color=json.loads(manifest.read_text("utf-8"))
        for n,rgba in name_to_color.items():
            mesh=trimesh.load_mesh(W/(n+".stl"),process=False)
            mesh.merge_vertices(digits_vertex=6)
            points.append(mesh.vertices)
            faces.append(mesh.faces+offset)
            colors.append(np.tile(rgba,(len(mesh.faces),1)))
            offset+=len(mesh.vertices)
    return np.asarray(np.concatenate(points),dtype=np.float32),np.concatenate(faces),np.concatenate(colors)

def scene(version,dim):
    v,t,c=render_info(version)
    pts=vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(v,deep=True))
    cells=vtk.vtkCellArray()
    cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(t)+1,3,dtype=np.int64),deep=True),
        numpy_to_vtkIdTypeArray(t.reshape(-1).astype(np.int64),deep=True))
    p=vtk.vtkPolyData()
    p.SetPoints(pts)
    p.SetPolys(cells)
    p.GetCellData().SetScalars(numpy_to_vtk(c.astype(np.uint8),deep=True))
    weld=vtk.vtkStaticCleanPolyData()
    weld.SetInputData(p)
    weld.ToleranceIsAbsoluteOn()
    weld.SetAbsoluteTolerance(0.)
    normal=vtk.vtkPolyDataNormals()
    normal.SetInputConnection(weld.GetOutputPort())
    normal.SetFeatureAngle(48.)
    normal.SplittingOn()
    normal.ConsistencyOff()
    mapper=vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normal.GetOutputPort())
    mapper.SetScalarModeToUseCellData()
    mapper.SetColorModeToDirectScalars()
    actor=vtk.vtkActor()
    actor.SetMapper(mapper)
    mat=actor.GetProperty()
    mat.SetAmbient(.30)
    mat.SetDiffuse(.81)
    mat.SetSpecular(.15)
    mat.SetSpecularPower(22.)
    mat.SetInterpolationToPhong()
    view=vtk.vtkRenderer()
    view.AddActor(actor)
    # Same lights for each stage and the matched comparison.
    view.SetBackground(.929,.920,.901)
    win=vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetShowWindow(False)
    win.SetMultiSamples(0)
    win.SetSize(*dim)
    win.AddRenderer(view)
    return view,win,v

def capture(version,target,poses,whole=False):
    dim=(1540,1120) if whole else (1150,1080)
    view,window,vertices=scene(version,dim)
    cam=view.GetActiveCamera()
    cam.ParallelProjectionOn()
    target.mkdir(exist_ok=True)
    for name,(direction,up) in poses.items():
        center=np.array((-16.,0.,39.) if whole else (-192.,0.,157.))
        scale=117.
        if whole:
            # Include the complete articulated tail and paws at each view
            # angle. Project actual saved vertices, with an image margin.
            along=np.asarray(direction,float);along/=np.linalg.norm(along)
            across=np.cross(-along,up);across/=np.linalg.norm(across)
            vertical=np.cross(across,-along)
            projected=vertices@np.asarray([across,vertical]).T
            low,high=projected.min(axis=0),projected.max(axis=0)
            middle=(low+high)*.5
            center=across*middle[0]+vertical*middle[1]+along*(center@along)
            width,height=high-low
            scale=.534*max(height,width*dim[1]/dim[0])
        cam.SetFocalPoint(*center)
        cam.SetPosition(*(center+800*np.array(direction)))
        cam.SetViewUp(*up)
        cam.SetParallelScale(scale)
        view.ResetCameraClippingRange()
        window.Render()
        p=vtk.vtkWindowToImageFilter()
        p.SetInput(window)
        p.ReadFrontBufferOff()
        p.Update()
        writer=vtk.vtkPNGWriter()
        writer.SetInputConnection(p.GetOutputPort())
        writer.SetFileName(str(target/(name+".png")))
        writer.Write()
        print(version,name,flush=True)
    window.Finalize()

def album(variant,folder):
    prior=W.parent/"ola-2eab1e8a-before"/"comparison" if variant=="native" else W/"old"
    if not (prior/"skos.png").is_file():
        assert variant!="native", "Restore the pinned 2eab1e8a reference views"
        capture("old",W/"old",PHOTO)
    capture(variant,folder,{**PHOTO,"lewy":EIGHT["left"],"kark":EIGHT["rear-three-quarter"]} if variant=="native" else PHOTO)
    capture(variant,folder,{"whole":THREE},True)
    f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",24)
    for pose,caption in (("skos","Widok ukośny"),("profil","Profil"),("przod","Przód")):
        third=pose=="skos"
        montage=Image.new("RGB",((3 if third else 2)*620,635),(238,235,230))
        draw=ImageDraw.Draw(montage)
        gallery=[]
        if third:
            gallery=[(Image.open(REFERENCE).convert("RGB").crop((750,66,1185,520)),"Wzór Oli")]
        gallery.extend([(Image.open(prior/(pose+".png")).convert("RGB"),"Poprzednia głowa · 2eab1e8a" if variant=="native" else "Poprzednia głowa"),
                       (Image.open(folder/(pose+".png")).convert("RGB"),"Nowa czaszka")])
        for i,(image,label) in enumerate(gallery):
            picture=ImageOps.contain(image,(620,583),Image.Resampling.LANCZOS)
            montage.paste(picture,(i*620+(620-picture.width)//2,52))
            draw.text((i*620+22,14),label,font=f,fill="#273341")
        montage.save(folder/("porownanie-"+pose+".png"))

if __name__=="__main__":
    if "--closed-preview" in sys.argv:
        album("final",HERE/"closed-preview")
    elif "--final" in sys.argv:
        folder=HERE/"comparison"
        assert (W/"native-final-scene.npz").is_file()
        album("native",folder)
        capture("native",HERE/"views",EIGHT,True)
    else:
        album("rough",HERE/"study")
