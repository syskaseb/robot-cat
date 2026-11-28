from pathlib import Path
import numpy as np,sys,json
from scipy.spatial.transform import Rotation
from mesh_core import M,readmesh,export
from head_parts import transform
P=np.array([-159.,0.,121.]);Y=np.array([-130.,0.,127.])
def joint(yaw,pitch):
    A=Rotation.from_euler('z',yaw,degrees=True).as_matrix()
    B=Rotation.from_euler('y',pitch,degrees=True).as_matrix()
    return A@B,A@(P-B@P-Y)+Y
def inv(s,yaw,pitch):
    R,p=joint(yaw,pitch);return transform(s,R.T,-R.T@p)
FIX=['Ola_Fore_Collar','H19_FrontFrame_Print','D24_FrontLowerShroud','D22_CSI_ParkingClip']
YAW=['Ola_Neck_Sleeve','D19D_YawSaddle','MG92B_Head_pitch','PITCH_REAL_REMOVABLE_SERVO_SADDLE','PITCH_FIXED_OUTER_RACE_CAP']
