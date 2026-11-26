"""Render and compare the complete opaque robot without retouching the model."""
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import trimesh
import vtk

from sculpt import HERE, WORK
from assemble import COLORS
import render_ola_head as gallery

# Approximate visual match at the two eye centers and the nose. The
# direction and distance are choices for display, not reverse-engineered
# camera parameters of the reference.
MATCH=((-0.774,0.606,0.186),(0,0,1))
CLOSE={"skos":MATCH,"przod":gallery.EIGHT["front"],"profil":gallery.EIGHT["right"],
       "lewy":gallery.EIGHT["left"],"kark":gallery.EIGHT["rear-three-quarter"]}
OLD_SHA="d12b930e5cc0b1aff213a738f54ddfcd28bf09d6fdf8236f7581f706601b77bf"
PRIOR_SHA="7f4853efc5424365982e69e8d3502bf54137d0e380b13b48729244c1f2a71a4b"

def read_scene(version):
    folder=WORK if version=="native" else gallery.W
    path=folder/"native-final-scene.npz"
    scene=np.load(path)
    if version!="preview":
        return scene["verts"],scene["faces"],scene["colors"]
    names=json.loads(path.with_name("native-final-scene-names.json").read_text())
    omit=[int(k) for k,v in names.items() if v in COLORS]
    keep=~np.isin(scene["ids"],omit)
    points=[scene["verts"]]
    faces=[scene["faces"][keep]]
    colors=[scene["colors"][keep]]
    offset=len(points[0])
    for name,rgb in COLORS.items():
        model=trimesh.load_mesh(WORK/(name+".stl"))
        points.append(model.vertices.astype(np.float32))
        faces.append(model.faces+offset)
        colors.append(np.tile(rgb,(len(model.faces),1)))
        offset+=len(model.vertices)
    return np.vstack(points),np.vstack(faces),np.vstack(colors)

def matched(version,target):
    dim=(990,940)
    view,window,_=gallery.scene(version,dim)
    camera=view.GetActiveCamera()
    center=np.array((-207.,0.,165.))
    landmarks={}
    for name,(direction,up) in CLOSE.items():
        along=np.array(direction,dtype=float)
        along/=np.linalg.norm(along)
        is_skew=name=="skos"
        camera.SetFocalPoint(*center)
        camera.SetPosition(*(center+(1400. if is_skew else 570.)*along))
        camera.SetViewUp(*up)
        camera.SetParallelProjection(not is_skew)
        camera.SetViewAngle(8.)
        camera.SetParallelScale(102.)
        view.ResetCameraClippingRange()
        window.Render()
        points=[]
        for y in (40.,-40.):
            view.SetWorldPoint(-223.,y,142.,1.)
            view.WorldToDisplay()
            x,z,_=view.GetDisplayPoint()
            points.append([x,dim[1]-z])
        landmarks[name]=points
        capture=vtk.vtkWindowToImageFilter()
        capture.SetInput(window)
        capture.ReadFrontBufferOff()
        capture.Update()
        out=vtk.vtkPNGWriter()
        out.SetInputConnection(capture.GetOutputPort())
        out.SetFileName(str(target/(name+".png")))
        out.Write()
        print(version,name,flush=True)
    (target/"eye-landmarks.json").write_text(json.dumps(landmarks))
    window.Finalize()

def align_skew(image, eyes):
    near,far=np.asarray(eyes,float)
    scale=132./np.linalg.norm(far-near)
    left,top=near-np.array((220.,273.))/scale
    return image.transform((490,427),Image.Transform.AFFINE,(1/scale,0.,left,0.,1/scale,top),
                           Image.Resampling.BICUBIC,fillcolor=(237,234,228))

def comparison(target,old):
    ref=Image.open(gallery.REFERENCE).convert("RGB")
    front=Image.open(gallery.REFERENCE.with_name("functional-eyes-approved-concept.png")).convert("RGB")
    front=front.crop((170,70,913,715))
    landmarks=[json.loads((p/"eye-landmarks.json").read_text()) for p in (old,target)]
    canvas=Image.new("RGB",(1500,1410),(237,234,228))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",24)
    for row,pose in enumerate(("skos","przod","profil")):
        items=[
            ((ref,front,None)[row],("Wzór Oli · 3/4","Koncepcja oczu · przód","Profil CAD")[row]),
            (Image.open(old/(pose+".png")),"7f4853ef"),
            (Image.open(target/(pose+".png")),"Poprawiona geometria"),
        ]
        for column,(image,label) in enumerate(items):
            y=row*470
            draw.text((column*500+24,y+9),label,fill="#252829",font=font)
            if image is None:
                continue
            if row==0:
                eyes=landmarks[column-1][pose] if column else ((950.,365.),(1091.,343.))
                image=align_skew(image,eyes)
            else:
                if column:
                    image=image.crop((42,22,940,911))
                image=ImageOps.contain(image,(490,427),Image.Resampling.LANCZOS)
            canvas.paste(image,(column*500+(500-image.width)//2,y+37))
    canvas.save(target/"porownanie-twarzy.png")

def eight_sheet(target):
    names=("front","right","rear","left","top","bottom","front-three-quarter","rear-three-quarter")
    labels=("Przód","Prawy bok","Tył","Lewy bok","Góra","Spód","Przedni skos","Tylny skos")
    sheet=Image.new("RGB",(1680,675),(237,234,228))
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",19)
    for i,(name,label) in enumerate(zip(names,labels)):
        x,y=(i%4)*420,(i//4)*337
        image=ImageOps.contain(Image.open(HERE/"views"/(name+".png")),(416,304),Image.Resampling.LANCZOS)
        draw.text((x+13,y+5),label,fill="#252829",font=font)
        sheet.paste(image,(x+(420-image.width)//2,y+28))
    sheet.save(target/"osiem-ujec.png")

def run(final):
    target=HERE/"comparison" if final else WORK/"preview"
    target.mkdir(parents=True,exist_ok=True)
    from _common import filesystem_sha
    previous=WORK.with_name("ola-portrait-7f4853ef")
    old=previous/"comparison"
    assert filesystem_sha(previous/"whole-cat26-ola-head-portrait.FCStd")==PRIOR_SHA
    receipt=json.loads((gallery.W/"native-final-scene-receipt.json").read_text())
    assert receipt["native_sha256"]==OLD_SHA
    gallery.render_info=read_scene
    version="native" if final else "preview"
    matched(version,target)
    comparison(target,old)
    if final:
        gallery.capture(version,HERE/"views",{**gallery.EIGHT,"front-three-quarter":MATCH},True)
        eight_sheet(target)

if __name__=="__main__":
    run("--final" in sys.argv)
