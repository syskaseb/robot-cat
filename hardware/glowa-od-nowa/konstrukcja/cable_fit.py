from pathlib import Path
import json,sys
import numpy as np
from mesh_core import readmesh
from cable import sample,band
from neck_fit import inv,joint
from head_parts import transform
folder=Path(sys.argv[1]);src=Path('tmp/native')
moving={n:readmesh(folder/(n+'.stl')).simplify(.07) for n in ('Maska','Potylica','Jarzmo')}
fixed={n:readmesh(src/(n+'.npz')).simplify(.04) for n in ('Ola_Fore_Collar','H19_FrontFrame_Print','D24_FrontLowerShroud','D22_CSI_ParkingClip','CF17_PI_PRIMARY_CSI','Pi4B_actual_PCB')}
yaw={n:readmesh(src/(n+'.npz')).simplify(.04) for n in ('Ola_Neck_Sleeve','D19D_YawSaddle','MG92B_Head_pitch')}
if (folder/'Oslona_Yaw.stl').exists():
    yaw['Ola_Neck_Sleeve']=readmesh(folder/'Oslona_Yaw.stl')
if (folder/'Kolnierz_staly.stl').exists():fixed['Ola_Fore_Collar']=readmesh(folder/'Kolnierz_staly.stl')
q=[]
for y in [-20,-10,0,10,20]:
 for p in [-10,-5,0,5,10]:
    pts,w,n,r=sample(y,p);c=band(pts,w,n);R,t=joint(y,p)
    cp=transform(c,R.T,-R.T@t)
    Ry,ty=joint(y,0);cy=transform(c,Ry.T,-Ry.T@ty)
    row={}
    for k,parts in [('fixed',fixed),('yaw',yaw),('pitch',moving)]:
        for tag,m in parts.items():
            b={'fixed':c,'yaw':cy,'pitch':cp}[k];u=m^b
            if u.volume()>.005:row[tag]=[round(u.volume(),3),np.round(u.bounding_box(),1).tolist()]
    if row:q.append([y,p,row])
(folder/'csi-przekroje.json').write_text(json.dumps(q))
for n in set(fixed)|set(yaw)|set(moving):
 a=[(d[n][0],y,p,d[n][1]) for y,p,d in q if n in d]
 if a:print(n,len(a),max(a),flush=True)

