"""Express all ray targets in the original eye coordinate system solely for measurement.
Collect the actual new factory solids from their independently reopened native BReps.
"""
from pathlib import Path
import numpy as np,sys,json
def frame(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    for name in ['Maska','Nos','Potylica','Oko_Cam','Oko_ToF']:
        a=np.load(folder/(name+'.npz'));v=a['v'].copy();v[:,0]+=11.5
        np.savez_compressed(out/(name+'.npz'),v=v,f=a['f'])
if __name__=='__main__':frame(*map(Path,sys.argv[1:3]))
