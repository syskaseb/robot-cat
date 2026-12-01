"""Projection of the complete removable nose and ray samples on the lower graphite skin."""
import numpy as np

def projection(shape,gap):
    section=shape.transform([[0,1,0,0],[0,0,1,0],[1,0,0,0]]).project()
    return section.offset(gap,circular_segments=80).to_polygons() if gap else section.to_polygons()

def bottom(outlines,y):
    cuts=[]
    for p in outlines:
        for a,b in zip(p,np.roll(p,-1,axis=0)):
            if (a[0]<=y<b[0]) or (b[0]<=y<a[0]):
                cuts.append(a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]))
    return min(cuts)

def first(shape,y,z):
    hits=shape.ray_cast([-345,y,z],[-220,y,z])
    if not hits:raise ValueError(('missing graphite',y,z))
    return hits[0].position[0]
