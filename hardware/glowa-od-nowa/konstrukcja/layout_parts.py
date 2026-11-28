"""Rigid placements relative to the frozen source. Active faces and component fasteners
on each board receive the same homogeneous transform as the complete purchased module."""
import numpy as np
from head_parts import EYE_SPEC,eye_coordinate
from mechanical import ROOT_X,ROOT_POS,CAP_X,CAP_POS
from scipy.spatial.transform import Rotation
def placements(names):
    d={}
    for name in names:
        key='Cam' if name=='D21_Camera_OEM' or name.startswith('D21_CAM_primary_') else 'ToF' if name=='D21_ToF' or name.startswith('D21_TOF_primary_') else None
        if key:
            B,q,h=eye_coordinate(key);cx,y,*_=EYE_SPEC[key]
            d[name]=np.c_[B,q+h*B[:,0]-B@np.array([cx,y,142.])]
        if name.startswith(('D22_Root_','D22_Back_')) and not name.endswith('_Driver'):
            s=1 if '_L_' in name else -1
            if 'Root' in name:
                B=Rotation.from_euler('z',90*s,degrees=True).as_matrix()
                old=np.array([-180.6,19.*s,155.])
                new=np.array([ROOT_X,ROOT_POS[0][0]*s,ROOT_POS[0][1]])
            else:
                B=np.eye(3);old=np.array([-157.25,73. if s==1 else -70.,145. if s==1 else 170.])
                new=np.array([CAP_X,CAP_POS[0][0]*s,CAP_POS[0][1]])
            d[name]=np.c_[B,new-B@old]
    return d
OLD_HEAD={'Ola_Cranium','Ola_Pitchback','Ola_Nose','Ola_Iris_Cam','Ola_Iris_ToF','Ola_Insert_Cam','Ola_Insert_ToF','Ola_Ear_Inlay_L','Ola_Ear_Inlay_R','D21_Carrier'}

