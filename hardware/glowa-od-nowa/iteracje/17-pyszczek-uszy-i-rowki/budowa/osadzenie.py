"""One rigid nose/keeper installation rotated about the rear chamber; paired cheeks follow."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
from geometria import ease
AXIS=np.array([-258.4,0.,160.7]);ANGLE=np.radians(11.7);RISE=1.1
R=np.array([[np.cos(ANGLE),0.,np.sin(ANGLE)],[0.,1.,0.],[-np.sin(ANGLE),0.,np.cos(ANGLE)]])
T=AXIS-R@AXIS+[0,0,RISE]
def transform(v,w):
    # Fractional rigid rotation interpolated about its physical pivot.
    a=ANGLE*w;c=np.cos(a);s=np.sin(a);x,y,z=(v.astype(float)-AXIS).T
    return (np.c_[c*x+s*z,y,-s*x+c*z+RISE*w]+AXIS).astype('f')
def build(base,src,out):
    out.mkdir(exist_ok=True,parents=True)
    for name in ('Maska','Nos','Rygiel_nosa'):
        p=src/(name+'.npz');a=np.load(p if p.exists() else base/p.name);v=a['v'];f=a['f']
        if name=='Maska':
            x,y,z=v.astype(float).T;sy=abs(y)
            muzzle=ease((-237.-x)/35.)*ease((67.-sy)/24.)*ease((203.-z)/24.)*ease((z-104.)/15.)
            sleeve=ease((-237.-x)/11.)*ease((27.-sy)/12.)*ease((183.-z)/12.)*ease((z-124.)/15.)
            # The side withdrawal and the ledge stopping the keeper remain
            # together with its guides; the upper optical seats are anchored.
            corridor=ease((x+276.)/8.)*ease((-232.-x)/16.)*ease((35.-sy)/6.)*ease((174.-z)/7.)*ease((z-147.)/7.)
            w=1-(1-muzzle)*(1-sleeve)*(1-corridor)
            samples=[]
            for n in ('Oko_Cam','Oko_ToF'):
                q=np.load(base/(n+'.npz'));tri=q['v'][q['f']];samples.extend([q['v'],tri.mean(1),(.5*(tri+np.roll(tri,1,axis=1))).reshape(-1,3)])
            gap=cKDTree(np.concatenate(samples)).query(v)[0]
            w*=ease((gap-2.5)/9.)
        else:w=np.ones(len(v))
        np.savez_compressed(out/(name+'.npz'),v=transform(v,w),f=f)
if __name__=='__main__':build(*map(Path,sys.argv[1:4]))
