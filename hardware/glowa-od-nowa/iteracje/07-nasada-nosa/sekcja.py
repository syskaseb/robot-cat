"""Anterior boundary of each sagittal cut of a triangulated part, in world millimetres."""
import numpy as np
from pathlib import Path
def line(v,f,y,z):
    tri=v[f];tri=tri[(tri[:,:,1].min(1)<=y)&(tri[:,:,1].max(1)>y)]
    pieces=[]
    hits=np.zeros((len(tri),2,2));count=np.zeros(len(tri),int)
    for a,b in ((0,1),(1,2),(2,0)):
        i=np.flatnonzero((tri[:,a,1]>y)!=(tri[:,b,1]>y))
        t=(y-tri[i,a,1])/(tri[i,b,1]-tri[i,a,1])
        hits[i,count[i]]=(tri[i,a,:]+t[:,None]*(tri[i,b,:]-tri[i,a,:]))[:,[0,2]]
        count[i]+=1
    for h in z:
        seg=hits[(hits[:,0,1]>h)!=(hits[:,1,1]>h)]
        if not len(seg):pieces.append(np.nan);continue
        a,b=seg[:,0],seg[:,1];xx=a[:,0]+(b[:,0]-a[:,0])*(h-a[:,1])/(b[:,1]-a[:,1]);pieces.append(xx.min())
    return np.array(pieces)
if __name__=='__main__':
    import sys
    q=np.load(Path(sys.argv[1])/'Maska.npz');z=np.arange(162.,210.01,1.)
    curves=[line(q['v'].astype(float),q['f'],y,z) for y in (0,4,9,15)]
    for j,h in enumerate(z):print(int(h),*[round(c[j],2) for c in curves],round(np.degrees(np.arctan2(1,np.gradient(curves[0])[j])),1))
