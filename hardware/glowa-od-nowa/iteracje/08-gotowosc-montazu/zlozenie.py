"""Checks specific to the cut, sections, microphone corner and installation sequence."""
from pathlib import Path
import numpy as np,sys,json
from mesh_core import readmesh,M,box
from ciagly import certify,boundary
from meshlib import mrmeshpy as mr
from oslona import recess,wall,ray
from neck_fit import inv,joint
from petla import paths
def run(base,new,scene,regen,out):
 shell=readmesh(new/'Oslona_Yaw.npz');prev=readmesh(base/'Oslona_Yaw.npz');inner=recess(base,M());shoe=wall()
 fixed=lambda n:readmesh(scene/(n+'.npz'))
 d={'powrot_wzgledem_H19':certify(inner,fixed('H19_FrontFrame_Print'),'yaw',20,.8),
 'oslona_przewodu_wzgledem_G19_RemoteR_pitch':certify(shell,fixed('G19_RemoteR_pitch'),'yaw',20,.5),
 'stopka_do_serwa_pitch_mm':shoe.min_gap(fixed('MG92B_Head_pitch'),10.),
 'stopka_wzgledem_potylicy':certify(readmesh(base/'Potylica.npz'),shoe,'pitch',10,.32)}
 print('interfejsy',[(k,v['dolna_granica_mm'] if isinstance(v,dict) else v)for k,v in d.items()],flush=True)
 d['dach_i_szyny']=dict(styk_siodlo_mm3=[(s^fixed('D19D_YawSaddle')).volume() for s in (prev,shell)],przyrost_stopki_polaczony_z_tuleja_mm3=(shoe^prev).volume())
 d['przekroj_tuleja_adapter_z132_75_R24']={'I7':ray(prev,24.,132.75),'I8':ray(shell,24.,132.75),'F0':ray(fixed('D20_F0_Open_Adapter'),24.,132.75)}
 d['przekroj_powrot_z163_5_R24']={'I7':ray(prev,24.,163.5),'I8':ray(shell,24.,163.5)}
 # The historical over-BUS arch is not needed here: current physical BUS stock sits at the rear of the body.
 xmax=max(float(np.max(np.asarray(paths(y,p,0.))[:,:,0])) for y in [-20,0,20] for p in [-10,0,10])+1.05
 d['BUS']=dict(x_max_koszulek_mm=xmax,x_min_wyposazonej_plytki_mm=fixed('E19_BUS_population').bounding_box()[0],dolna_granica_odstepu_w_X_mm=fixed('E19_BUS_population').bounding_box()[0]-xmax)
 if regen.exists():
  other=readmesh(regen)
  d['odtworzenie']=dict(roznica_objetosci_mm3=other.volume()-shell.volume(),maks_odleglosc_wierzcholka_od_przeciwnej_powierzchni_mm=float(mr.findMaxDistanceSq(boundary(other),boundary(shell)))**.5)
 d['w_strefie_stalego_kolnierza_EXT']={'punkt_xy':[-26.2,-39.18],'obie_granice_z_mm':[float(h.position[2])for h in fixed('Kolnierz_staly').ray_cast([-26.2,-39.18,175.],[-26.2,-39.18,190.])]}
 out.write_text(json.dumps(d,indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
