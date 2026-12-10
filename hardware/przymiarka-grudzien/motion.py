from model import *
from itertools import product

def sweep(head):
    # The lip must be absent in this tunnel. Check it on the reopened mesh.
    floor=85.79
    assert head.bounding_box()[2]>floor
    lo=np.array([-150.99,-27.99,60])
    hi=np.array([-100.01,27.99,150])
    assert (head^block(lo,hi)).is_empty()
    # Inverse motion of obstacle corners in head coordinates. Distance to the
    # complement of the tunnel or to the bottom plane gives a lower bound.
    def lower(bb,fixed):
        p=np.array(list(product(*bb.T)))
        yaws=np.arange(-20,20.01,.5) if fixed else [0]
        yaw=Rotation.from_euler('z',np.array(yaws)[:,None],degrees=True).as_matrix()
        pitch=Rotation.from_euler('y',np.arange(-10,10.01,.5)[:,None],degrees=True).as_matrix()
        q=(p-[-130,0,127])@yaw+[29,0,6]
        v=q[None,:,:,:]@pitch[:,None]+[-159,0,121]
        gap=np.minimum((v-lo).min(axis=(-1,-2)),(hi-v).min(axis=(-1,-2)))
        below=floor-v[:,:,:,2].max(axis=-1)
        # 0.25 degree half-step at each joint, including between grid points.
        ry=np.linalg.norm(p[:,:2]-[-130,0],axis=1).max() if fixed else 0
        rp=np.linalg.norm(q[:,:,[0,2]],axis=-1).max()+ry*np.deg2rad(.25)
        return np.maximum(gap,below).min()-(ry+rp)*np.deg2rad(.25)

    servo=list(solids(shape('MG92B_Head_yaw')))
    assert len(servo)==6
    fixed=[bounds(s) for i,s in enumerate(servo) if i not in (1,5)]
    # Tighten the bound at the case shoulder using real cross sections.
    for a,b in [(70,78),(78,79),(79,80),(80,81),(81,86)]:
        fixed.append(bounds(boolean(servo[1],box([-160,-20,a],[-110,20,b]))))
    print('MG fixed',np.round([lower(bb,True) for bb in fixed],3))
    moving=[k for k in objects if k.startswith(('YAW_HORN_','YAW_FACTORY_','YAW_ORIGINAL_'))]
    gaps={k:lower(bounds(shape(k)),False) for k in moving}
    gaps['shaft']=lower(bounds(servo[5]),False)
    print('moving',min(gaps.items(),key=lambda p:p[1]))
    assert min(lower(bb,True) for bb in fixed)>0 and min(gaps.values())>0
