"""Transverse material and fitted hardware in the removable cover's neutral frame."""
import json,sys
from pathlib import Path
import numpy as np
from neck_fit import joint
HEIGHTS=[138.6126,134.9653,131.3179,127.6705]
def section(mesh,z):
    v,f=mesh
    tri=v[f];tri=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>z)]
    points=np.zeros((len(tri),2,2));count=np.zeros(len(tri),int)
    for i,j in ((0,1),(1,2),(2,0)):
        a,b=tri[:,i],tri[:,j];idx=np.flatnonzero((a[:,2]>z)!=(b[:,2]>z))
        t=(z-a[idx,2])/(b[idx,2]-a[idx,2])
        points[idx,count[idx]]=a[idx,:2]+t[:,None]*(b[idx,:2]-a[idx,:2]);count[idx]+=1
    return points
def mesh(file):
    with np.load(file) as d:return d['v'].astype(float),d['f']
def rows(src,stock,out):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.collections import LineCollection
    fig=Figure(figsize=(11,8));FigureCanvasAgg(fig);axes=fig.subplots(2,2).ravel();result={}
    colors={'Potylica':'#1a7982','Maska':'#778a8a','Oslona_Yaw':'#ad602b','Kolnierz_staly':'#a5a6ac','Jarzmo':'#30333a','D19D_YawSaddle':'#933d52','MG92B_Head_pitch':'#433d72'}
    for z,ax in zip(HEIGHTS,axes):
        rr={}
        for name,c in colors.items():
            path=(src if (src/(name+'.npz')).exists() else stock)/(name+'.npz')
            v,f=mesh(path)
            neutral=section((v,f),z)
            ax.add_collection(LineCollection(neutral,colors=c,linewidths=1.0,label=name))
            angles=(-10,0,10) if name in ('MG92B_Head_pitch','D19D_YawSaddle','Oslona_Yaw') else (0,)
            yy=[]
            for a in angles:
                R,t=joint(0,a)
                ps=section(((v-t)@R,f),z).reshape(-1,2)
                # Read spans separately on either side of the proposed oblique joint.
                for x0,x1 in ((-195,-171),(-171,-160),(-160,-145)):
                    p=ps[(ps[:,0]>=x0)&(ps[:,0]<=x1)]
                    if len(p):yy.append([a,x0,x1,round(p[:,1].min(),2),round(p[:,1].max(),2)])
            rr[name]=yy
        ax.set(xlim=(-208,-128),ylim=(-90,90),xlabel='X [mm]',ylabel='Y [mm]',title=f'Z = {z:.2f} mm');ax.grid(alpha=.2)
        result[str(z)]=rr
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=4,fontsize=9)
    fig.subplots_adjust(bottom=.16,hspace=.34);fig.savefig(out/'przekroje-zlozenia.png',dpi=130)
    (out/'miejsca.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':rows(*map(Path,sys.argv[1:4]))
