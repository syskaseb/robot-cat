"""Sections of both physical sensor seats in the reopened assembly."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh

from sculpt import HERE, WORK

def section():
    scene=np.load(WORK/"native-final-scene.npz")
    names=json.loads((WORK/"native-final-scene-names.json").read_text())
    pts,faces,ids=scene["verts"],scene["faces"],scene["ids"]
    colors={"Ola_Cranium":"#34383d","Ola_Nose":"#593d34",
          "Ola_Iris_Cam":"#bb8336","Ola_Iris_ToF":"#bb8336","Ola_Insert_Cam":"#18191b",
          "Ola_Insert_ToF":"#18191b","D21_Camera_OEM":"#427454","D21_ToF":"#427454",
          "D21_Carrier":"#587089"}
    meshes={}
    for index,name in names.items():
        if name not in colors:continue
        sub=faces[ids==int(index)]
        a,b=np.unique(sub,return_inverse=True)
        meshes[name]=trimesh.Trimesh(pts[a],b.reshape(-1,3),process=False)
    picture=Image.new("RGB",(1000,660),"#efedea")
    draw=ImageDraw.Draw(picture)
    head=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",28)
    body=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",21)
    draw.text((34,19),"Przekroje opraw na rzeczywistych osiach sensorów",font=head,fill="#222528")
    for row,(sensor,y) in enumerate((("Kamera",40.),("ToF",-40.))):
        top=78+row*248
        draw.text((35,top+43),sensor,font=head,fill="#222528")
        draw.text((35,top+84),f"Y = {y:.0f} mm",font=body,fill="#222528")
        for n,mesh in meshes.items():
            if mesh.bounds[0,1]>=y or mesh.bounds[1,1]<=y:continue
            crossings=trimesh.intersections.mesh_plane(mesh,(0,1,0),(0,y,0))
            for p,q in crossings:
                if (min(p[0],q[0])>-155. or min(p[2],q[2])>171.
                   or max(p[2],q[2])<109.):continue
                segment=[(245.+(v[0]+257.)*3.60,top+223.-(v[2]-109.)*3.60)
                         for v in (p,q)]
                draw.line(segment,fill=colors[n],width=3)
    items=(("maska","#34383d"),("oprawa","#18191b"),("tęczówka","#bb8336"),
           ("czujnik","#427454"),("nośnik","#587089"))
    for i,(label,c) in enumerate(items):
        x=37+i*184
        draw.line(((x,611),(x+28,611)),fill=c,width=6)
        draw.text((x+38,598),label,font=body,fill="#222528")
    picture.save(HERE/"comparison/przekroj-optyki.png")

def ear_sections():
    scene=np.load(WORK/"native-final-scene.npz")
    names=json.loads((WORK/"native-final-scene-names.json").read_text())
    pts,faces,ids=scene["verts"],scene["faces"],scene["ids"]
    colors={"Ola_Cranium":"#34383d","Ola_Ear_Inlay_L":"#873f26"}
    meshes={}
    for index,name in names.items():
        if name in colors:
            sub=faces[ids==int(index)]
            a,b=np.unique(sub,return_inverse=True)
            meshes[name]=trimesh.Trimesh(pts[a],b.reshape(-1,3),process=False)
    picture=Image.new("RGB",(960,480),"#efedea")
    draw=ImageDraw.Draw(picture)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",27)
    detail=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",19)
    draw.text((27,19),"Dwa poziome przekroje małżowiny z modelu FreeCAD",font=font,fill="#222528")
    for i,z in enumerate((191.,216.)):
        x=27+i*465
        draw.text((x+4,79),f"Z = {z:.0f} mm",font=detail,fill="#222528")
        for name,mesh in meshes.items():
            crossings=trimesh.intersections.mesh_plane(mesh,(0,0,1),(0,0,z))
            for a,b in crossings:
                if min(a[1],b[1])<30. or max(a[1],b[1])>88.:
                    continue
                if min(a[0],b[0])<-215. or max(a[0],b[0])>-151.:
                    continue
                segment=[(x+(v[1]-30.)*5.05,426.-(v[0]+214.)*5.05) for v in (a,b)]
                draw.line(segment,fill=colors[name],width=4)
    draw.line(((34,452),(61,452)),fill=colors["Ola_Cranium"],width=5)
    draw.text((72,439),"grafitowa małżowina",font=detail,fill="#222528")
    draw.line(((294,452),(321,452)),fill=colors["Ola_Ear_Inlay_L"],width=5)
    draw.text((332,439),"wkładka z wklęsłym dnem",font=detail,fill="#222528")
    picture.save(HERE/"comparison/przekroje-ucha.png")

if __name__=="__main__":
    section()
    ear_sections()
