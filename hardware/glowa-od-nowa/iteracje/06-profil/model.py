"""Bilateral sagittal guides for the frontal sheet and the posterior vault, mm."""
from pathlib import Path
import sys,json
import numpy as np
from arc_design import biarc
from head_parts import eye_coordinate
from functools import lru_cache

# (world Z, signed X correction, dX/dZ). Negative X points towards the nose.
BROW=((210,0,0),(222,-1.0,0),(239,2.3,0),(258,0,0))
VAULT=((211,0,0),(224,3.4,.18),(230,4.1,0),(246,0,0))
def fade(lo,hi,v):
    t=np.clip((v-lo)/(hi-lo),0,1)
    return t*t*t*(10+t*(-15+6*t))
@lru_cache(maxsize=2)
def rail(stations):
    seq=[];dimensions=[]
    for (a,b,s),(c,d,t) in zip(stations,stations[1:]):
        for edge in biarc([a,b],[1,s],[c,d],[1,t]).edges:
            points=edge.points(241);seq.extend(points)
            dimensions.append({'typ':edge.kind,'parametry':edge.p.tolist()})
    xy=np.asarray(seq)
    if (np.diff(xy[:,0])<-.0001).any():raise ValueError('Folded guide')
    return xy,dimensions
def guide(z,stations):
    xy,_=rail(stations)
    return np.interp(z,xy[:,0],xy[:,1])
def transform(n,v):
    x,y,z=v.T;ab=np.abs(y);q=v.astype(float).copy()
    if n in ('Maska','Nos','Rygiel_nosa'):
        from pysk import bend
        q=bend(n,v)
        if n=='Maska':
            q[:,0]+=guide(z,BROW)*(1-fade(38,78,ab))*(1-fade(-257,-231,x))
    # One transverse shoulder on both sides of the split. Leave screws,
    # deep lands, accepted lower jaw and ear roots on their datums.
    if n in ('Maska','Potylica'):
        shoulder=fade(65,80,ab)*fade(-248,-211,x)*(1-fade(-186,-169,x))*fade(152,181,z)*(1-fade(195,209,z))
        q[:,1]-=np.sign(y)*2.4*shoulder
    if n=='Potylica':
        # Stand the upper rear meridian farther back; avoid the central
        # moving track below the roof and the lateral root of each pinna.
        gate=fade(-180,-142,x)*(1-fade(66,80,ab)*fade(198,222,z))
        gate*=1-(1-fade(34,57,ab))*(1-fade(198,214,z))
        from nasady import clearance
        q[:,0]+=guide(z,VAULT)*gate*fade(1.6,14.,clearance(x,y,z))
    return q
NAMES=('Maska','Potylica','Nos','Rygiel_nosa')
def run(base,out):
    import trimesh
    out.mkdir(parents=True,exist_ok=True)
    for n in NAMES:
        d=np.load(base/(n+'.npz'));v=d['v'].astype(float);f=d['f']
        if n=='Maska':
            from siatka_panelu import refine
            v,f=refine(v,f)
        q=transform(n,v)
        q=q.astype('f')
        if n=='Maska':
            from triangulacja import clean
            q,f=clean(q,f)
        np.savez_compressed(out/(n+'.npz'),v=q,f=f)
        trimesh.Trimesh(q,f,process=False).export(out/(n+'.stl'))
    (out/'luki.json').write_text(json.dumps({'osie':['Z','delta_X'],'twarz':rail(BROW)[1],'sklepienie':rail(VAULT)[1]},indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
