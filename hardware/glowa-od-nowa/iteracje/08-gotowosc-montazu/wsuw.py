"""Neutral vertical presentation of the sleeve. Existing mounting contacts are reported separately."""
from pathlib import Path
import sys,json,numpy as np
from mesh_core import readmesh,M
from head_parts import eye_coordinate,transform,local_field
def run(base,new,scene,out):
 a=readmesh(base/'Oslona_Yaw.npz');b=readmesh(new/'Oslona_Yaw.npz')
 add=b-a;names=['D20_F0_Open_Adapter','F0_FHAC0002_30A','MG92B_Head_pitch','PITCH_REAL_REMOVABLE_SERVO_SADDLE','D19D_YawSaddle','H19_FrontFrame_Print','D20_POST_Aft_Slotted','D24_FrontLowerShroud','Kolnierz_staly']
 data={}
 for n in names:
  item=readmesh(scene/(n+'.npz'));rows=[]
  for dz in (0,1,2,4,8,12,18,25,33,45,60,90):
   q=item.translate([0,0,-dz])
   rows.append([dz,*[round((m^q).volume(),4) for m in [a,b,add]]])
  data[n]=rows
 out.write_text(json.dumps(data,indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
