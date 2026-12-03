"""Paired first intersections on the visible pad, in the assembled frame."""
from mesh_core import readmesh
from pathlib import Path
import numpy as np,sys,json
from matplotlib import pyplot as plt
def run(folders,out):
    fig,ax=plt.subplots(1,3,figsize=(11,3.8),constrained_layout=True)
    data={}
    for folder in folders:
        root=Path(folder);m=readmesh(root/'Maska.npz');name=root.parent.name
        data[name]={}
        for z,plot in zip([145.,152.,159.],ax):
            y=np.arange(0.,63.,.5)
            xx=np.array([next((h.position[0] for h in m.ray_cast([-380,s,z],[-190,s,z])),np.nan) for s in y])
            plot.plot(y,xx,label=name,lw=1.3);plot.set_title('Z = %g mm'%z);plot.set_aspect('equal')
            plot.set(xlabel='|Y| od osi [mm]',ylabel='X obrysu [mm]');plot.grid(alpha=.22)
            print(name,z,xx[[40,44,52,60,70,80,90,100,110]],flush=True)
            data[name][z]=list(zip(y,xx))
    ax[0].legend();fig.savefig(out+'.png',dpi=135);Path(out+'.json').write_text(json.dumps(data))
if __name__=='__main__':run(sys.argv[2:],sys.argv[1])
