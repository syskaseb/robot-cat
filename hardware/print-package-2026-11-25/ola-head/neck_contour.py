"""Read the first opaque surface along parallel rays through the complete head joint."""
import json
from pathlib import Path
import numpy as np
import vtk
from head_checks import poly
from head_surface import W

def locator(scene):
    s=np.load(scene)
    names=json.loads(scene.with_name(scene.stem+"-names.json").read_text())
    loc=vtk.vtkStaticCellLocator()
    shape=poly(s["verts"],s["faces"])
    loc.SetDataSet(shape)
    loc.BuildLocator()
    return loc,s["ids"],names

def hit(data,start,end):
    loc,ids,names=data
    t,sub,cell=vtk.reference(0.),vtk.reference(0),vtk.reference(0)
    pos=[0.]*3
    if loc.IntersectWithLine(start,end,.0001,t,pos,[0.]*3,sub,cell):
        return names[str(ids[int(cell)])],pos
    return "",[0.]*3

if __name__=="__main__":
    scene=locator(W/"native-final-scene.npz")
    for view in ("top","side"):
        labels={}
        for row in (range(80,-81,-5) if view=="top" else range(216,79,-4)):
            line=[]
            for x in range(-190,-69,3):
                start,end=((x,row,300),(x,row,65)) if view=="top" else ((x,165,row),(x,-165,row))
                n,p=hit(scene,start,end)
                if n not in labels:
                    labels[n]=chr(65+len(labels))
                line.append(labels[n] if n else ".")
            print(row,''.join(line))
        print(labels)
