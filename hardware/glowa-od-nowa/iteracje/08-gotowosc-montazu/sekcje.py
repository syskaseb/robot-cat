"""Paired full material cuts, using world meshes read back from each FCStd."""
from pathlib import Path
import sys,numpy as np,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from mesh_core import readmesh
from neck_fit import joint
from head_parts import transform
from petla import paths
from tof_route import tube
def draw(base,new,scene,out):
 palette={'Oslona_Yaw':('Tuleja obrotowa','#b75f00'),'Kolnierz_staly':('Stały kołnierz','#125b78'),'D20_F0_Open_Adapter':('Adapter F0','#af2047'),'F0_FHAC0002_30A':('FHAC z bezpiecznikiem','#89364e'),'H19_FrontFrame_Print':('Rama H19','#737f80'),'E19_ReSpeakerSource':('ReSpeaker','#417239'),'D19D_YawMatedPair':('Wtyk osi','#7e50a0'),'EXT':('Cztery żyły ToF','#076957')}
 fig,axes=plt.subplots(2,4,figsize=(16.5,7.3),layout='constrained')
 for i,(tag,src) in enumerate([('I7',base),('I8',new)]):
  for j,(lab,z) in enumerate([('Z',132.75),('Z',151.),('Z',163.5),('X',-24.)]):
   ax=axes[i,j];names=['Oslona_Yaw','D20_F0_Open_Adapter','H19_FrontFrame_Print','F0_FHAC0002_30A','Kolnierz_staly'] if j<3 else ['Kolnierz_staly','D19D_YawMatedPair','EXT']
   for n in names:
    meshes=[tube(q,1.05,24) for q in paths(20,-10,17. if i==0 else 0.)]if n=='EXT'else[readmesh((src if (src/(n+'.npz')).is_file()else scene)/(n+'.npz'))]
    for m in meshes:
     if j==3:m=m.rotate([0,-90,0])
     for poly in m.slice(z).to_polygons():
      q=np.vstack([poly,poly[:1]])
      xx,yy=(q[:,0],q[:,1])if j<3 else(q[:,1],-q[:,0])
      ax.plot(xx,yy,color=palette[n][1],lw=1.6 if n in ['Oslona_Yaw','EXT'] else 1.)
   ax.set_aspect('equal');ax.grid(alpha=.16)
   if j<3:ax.set_xlim(-116,-31);ax.set_ylim(-20,65);ax.set_xlabel('X [mm]');ax.set_ylabel('Y [mm]')
   else:ax.set_xlim(-56,-18);ax.set_ylim(151,187);ax.set_xlabel('Y [mm]');ax.set_ylabel('Z [mm]')
   ax.set_title(f'{tag} · {lab} = {z:g} mm'+(' · +20°/−10°' if j==3 else ' · neutralna'))
 fig.legend(handles=[Line2D([0],[0],color=c,label=t,lw=2)for n,(t,c)in palette.items()if n!='E19_ReSpeakerSource'],loc='outside lower center',ncols=4,fontsize=9)
 fig.savefig(out,dpi=135);plt.close(fig)
if __name__=='__main__':draw(*map(Path,sys.argv[1:5]))
