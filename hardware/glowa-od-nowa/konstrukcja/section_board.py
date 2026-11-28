from pathlib import Path
import sys,csv,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mesh_core import readmesh
def run(read,out,view):
    samples=np.genfromtxt(out/'przekroje-pyszczka.csv',delimiter=';',dtype=None,encoding='utf-8-sig',names=True)
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.1),layout='constrained')
    for y,color in [(0,'#303238'),(15,'#ad663c'),(25,'#347892'),(40,'#6e7b51')]:
        s=samples[samples['Y_mm']==y]
        axes[0].plot(s['najbardziej_przednie_X_mm'],s['Z_mm'],c=color,lw=1.9,label=f'Y = {y} mm')
    ax=axes[0];ax.set(xlabel='X [mm]    ← przód',ylabel='Z [mm]',title='Zewnętrzny profil od nosa do spodu głowy');ax.set_aspect('equal');ax.legend(fontsize=8)
    m=readmesh(read/'Maska.npz')
    for x,c in [(-292,'#ad663c'),(-285,'#347892'),(-277,'#6e7b51')]:
        points=[]
        for y in np.linspace(-52,52,197):
            h=m.ray_cast([x,y,93],[x,y,149])
            if h:points.append([y,h[0].position[2]])
        if points:
            a=np.asarray(points);axes[1].plot(a[:,0],a[:,1],color=c,lw=1.9,label=f'X = {x} mm')
    ax=axes[1];ax.set(xlabel='Y [mm]',ylabel='Pierwsza powierzchnia od spodu, Z [mm]',title='Przekroje poprzeczne obu poduszek i brody');ax.set_aspect('equal');ax.legend(fontsize=8)
    for ax in axes:ax.grid(alpha=.22);ax.spines[['top','right']].set_visible(False)
    view.mkdir(exist_ok=True);fig.savefig(view/'przekroje-pyszczka.png',dpi=137);plt.close(fig)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))


