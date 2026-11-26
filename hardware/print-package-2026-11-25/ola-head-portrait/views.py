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
PRIOR_SHA="93c5875b8faa7f5c50a93e44e01a26ef720a1ed91df61179126cb4c96117628d"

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

def align_front(image,eyes):
    center=np.asarray(eyes).mean(axis=0)
    scale=182./np.linalg.norm(np.subtract(*eyes))
    left,top=center-np.array((245.,267.))/scale
    return image.transform((490,427),Image.Transform.AFFINE,
                           (1./scale,0.,left,0.,1./scale,top),Image.Resampling.BICUBIC,
                           fillcolor=(237,234,228))

def frontal_ear_metrics(target):
    landmarks=json.loads((target/"eye-landmarks.json").read_text())["przod"]
    photo=Image.open(gallery.REFERENCE.with_name("approved-head-front-2026-11-26.jpg")).convert("RGB")
    cad=Image.open(target/"przod.png").convert("RGB")
    images={"photograph":align_front(photo,((374.,683.),(911.,683.))),
            "cad":align_front(cad,landmarks)}
    report={}
    for key,image in images.items():
        rgb=np.asarray(image)
        dark=rgb.mean(axis=2)<145.
        report[key]={}
        for name,x0,x1 in (("left",34,193),("right",297,456)):
            usable=dark[:126,x0:x1]
            # Reject isolated anti-alias and border pixels at crown apex.
            first=int(np.where(np.sum(usable,axis=1)>=3)[0][0])
            eye_spacing=182
            y=np.arange(first+round(.08*eye_spacing),first+round(.23*eye_spacing)+1)
            endpoints=[]
            for row in y:
                x=np.where(usable[row])[0]+x0
                if len(x)>8:
                    endpoints.append((row,x[0],x[-1]))
            stations=np.asarray(endpoints,dtype=float)
            assert len(stations)>14,(key,name,stations)
            theta=np.rad2deg(np.arctan(np.polyfit(stations[:,0],stations[:,1:],1)[0]))
            probe=first+round(.06*eye_spacing)
            apex_pixels=np.where(usable[probe])[0]+x0
            width=len(apex_pixels)
            assert width and not np.any(stations[:,1:]==x0) and not np.any(stations[:,1:]==x1-1)
            report[key][name]={"included_angle_deg":round(float(abs(theta[1]-theta[0])),2),
                               "edge_tilt_from_vertical_deg":theta.round(2).tolist(),
                               "bisector_from_vertical_deg":round(float(np.mean(theta)),2),
                               "near_tip_width_px_normalized":width,"first_row_px":first,
                               "tip_region_centroid_x_px":round(float(np.mean(apex_pixels)),2),
                               "tip_height_in_eye_spacings":round((267-first)/eye_spacing,4),
                               "fit_rows_px":[int(y[0]),int(y[-1])]}
    photo_y=np.flatnonzero(np.asarray(images["photograph"])[:,243:248].mean(axis=(1,2))<145.)[0]
    shell=trimesh.load_mesh(WORK/"Ola_Cranium.stl")
    central_forehead=shell.vertices[(np.abs(shell.vertices[:,1])<=1.0)&(shell.vertices[:,0]<-180.)]
    report["central_forehead_height_in_eye_spacings"]={
        "photograph":round((267-int(photo_y))/182.,4),
        "cad":round(float((central_forehead[:,2].max()-142.)/80.),4),
    }
    report["method"]={"aligned_eye_distance_px":182,
                      "fit_depth_below_apex_in_eye_spacings":[.08,.23],
                      "near_tip_width_depth_in_eye_spacings":.06,
                      "note":"Projected image only. Both edges use independent straight line fits below the rounded apex. Fixed lateral windows exclude the robot tail and cranial crossover. CAD center crown is the orthographic projection of the actual anterior shell at its middle strip because the tail overlaps it in the full assembly image."}
    (WORK/"front-geometry.json").write_text(json.dumps(report,indent=2)+"\n")
    print("frontal ears",report,flush=True)

def comparison(target,old,prior_label="93c5875b"):
    ref=Image.open(gallery.REFERENCE).convert("RGB")
    front=Image.open(gallery.REFERENCE.with_name("approved-head-front-2026-11-26.jpg")).convert("RGB")
    landmarks=[json.loads((p/"eye-landmarks.json").read_text()) for p in (old,target)]
    canvas=Image.new("RGB",(1500,1410),(237,234,228))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",24)
    for row,pose in enumerate(("skos","przod","profil")):
        items=[
            ((ref,front,None)[row],("Wzór Oli · 3/4","Zatwierdzony wzór · przód","Profil CAD")[row]),
            (Image.open(old/(pose+".png")),prior_label),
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
            elif row==1:
                eyes=landmarks[column-1][pose] if column else ((374.,683.),(911.,683.))
                image=align_front(image,eyes)
            else:
                image=ImageOps.contain(image.crop((42,22,940,911)),(490,427),Image.Resampling.LANCZOS)
            canvas.paste(image,(column*500+(500-image.width)//2,y+37))
    canvas.save(target/"porownanie-twarzy.png")

def ear_overlay(target):
    """Visible contours in the already aligned photographic camera."""
    from scipy import ndimage

    landmarks=json.loads((target/"eye-landmarks.json").read_text())["skos"]
    raw=Image.open(target/"skos.png").convert("RGB")
    photo=Image.open(gallery.REFERENCE).convert("RGB")
    cad=align_skew(raw,landmarks)
    reference=align_skew(photo,((950.,365.),(1091.,343.)))
    current=np.asarray(cad,dtype=np.int16)

    def lines(rgb):
        silhouette=np.zeros(rgb.shape[:2],dtype=bool)
        opening=np.zeros_like(silhouette)
        dark=np.max(rgb,axis=2)<161
        brown=(rgb[:,:,0]-rgb[:,:,1]>=4)&(rgb[:,:,1]-rgb[:,:,2]>=2)&(rgb[:,:,0]<155)
        for x0,x1,y0,y1 in ((66,205,45,226),(238,375,10,167)):
            shape=np.s_[y0:y1,x0:x1]
            outer=dark[shape]
            silhouette[shape]=outer&ndimage.binary_dilation(~outer,border_value=0)
            dense=ndimage.gaussian_filter(brown[shape].astype(float),1.1)>.42
            material=ndimage.binary_fill_holes(ndimage.binary_closing(dense,iterations=2))
            labels,count=ndimage.label(material)
            if count:
                sizes=np.bincount(labels.ravel(),minlength=count+1)
                sizes[0]=0
                material=labels==np.argmax(sizes)
                opening[shape]=material&~ndimage.binary_erosion(material)
        return silhouette|opening

    canvas=Image.new("RGB",(990,327),(237,234,228))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",20)
    draw.text((22,16),"Wzór Oli · ujęcie 3/4",font=font,fill="#252829")
    draw.text((512,16),"CAD wyrównany na oczach",font=font,fill="#252829")
    alpha=np.asarray(cad).copy()
    orange=ndimage.binary_dilation(lines(current))
    alpha[orange]=(255,174,79)
    canvas.paste(reference.crop((0,0,490,248)),(5,49))
    canvas.paste(Image.fromarray(alpha).crop((0,0,490,248)),(495,49))
    # Reading the visible borders in the JPG. The covered parts of
    # the rear edge have no projected reference line.
    traces=[
        [(815,301),(805,279),(797,241),(795,204),(801,164),(812,141),
         (825,133),(839,135),(859,147),(881,173),(901,204),(918,236)],
        [(814,281),(807,250),(809,208),(813,171),(820,153),(830,148),
         (848,157),(865,171),(886,198),(906,232),(880,240),(853,251),(831,269),(814,281)],
        [(976,197),(989,167),(1010,139),(1033,116),(1053,101),(1068,94),
         (1076,94),(1082,103),(1085,127),(1085,153),(1084,184),(1083,213),(1081,237)],
        [(1031,207),(1039,177),(1048,146),(1062,117),(1073,105),(1077,108),
         (1078,126),(1078,149),(1077,178),(1075,205),(1073,228)],
    ]
    scale=132./np.hypot(1091.-950.,343.-365.)
    for path in traces:
        mapped=[(495.+220.+(x-950.)*scale,49.+273.+(y-365.)*scale)
                for x,y in path if 273.+(y-365.)*scale<247.]
        if len(mapped)>=2:
            draw.line(mapped,fill=(65,204,230),width=2,joint="curve")
    draw.text((26,298),"Cyjan · odczyt widocznych krawędzi JPG",font=font,fill="#205363")
    draw.text((530,298),"Bursztyn · widoczne krawędzie CAD",font=font,fill="#8a4d00")
    canvas.save(target/"obrysy-uszu.png")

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
    previous=WORK.with_name("ola-portrait-93c5875b")
    old=previous/"comparison"
    assert filesystem_sha(previous/"whole-cat26-ola-head-portrait.FCStd")==PRIOR_SHA
    receipt=json.loads((gallery.W/"native-final-scene-receipt.json").read_text())
    assert receipt["native_sha256"]==OLD_SHA
    gallery.render_info=read_scene
    if final:
        native=json.loads((HERE/"native-head-readback.json").read_text())
        scene=json.loads((WORK/"native-final-scene-receipt.json").read_text())
        assert scene["native_sha256"]==native["sha256"]
    version="native" if final else "preview"
    matched(version,target)
    comparison(target,old)
    frontal_ear_metrics(target)
    if final:
        gallery.capture(version,HERE/"views",{**gallery.EIGHT,"front-three-quarter":MATCH},True)
        eight_sheet(target)
        ear_overlay(target)

if __name__=="__main__":
    run("--final" in sys.argv)
