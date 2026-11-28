"""300 mm Raspberry Pi standard-to-standard cable. The free section is 290 mm.
The rear route consists of two tangent R14 quarters. The moving loop is a
single cubic with straight connector lands and a bounded twist of the ribbon."""
from pathlib import Path
import numpy as np, json,sys
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation
from layout_parts import placements
from neck_fit import joint
PI_END=np.array([-62.5,-16.5,105.1])
GUIDE=np.array([-128.,-16.5,160.])
CAM_END=np.array([-216.895,40.,151.092])
WIDTH=16.8
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def fixed():
    r=14.;a=np.linspace(0,np.pi/2,33)
    e1=GUIDE+[0,0,-1.5]
    arc1=e1+np.c_[r*(1-np.cos(a)),np.zeros(len(a)),-r*np.sin(a)]
    x2=PI_END[0]-r
    e2=np.array([x2,e1[1],e1[2]-r])
    arc2=e2+np.c_[r*np.sin(a),np.zeros(len(a)),r*(np.cos(a)-1)]
    return np.vstack([GUIDE,arc1,arc2,PI_END])
def sample(yaw,pitch):
    B=placements(['D21_Camera_OEM'])['D21_Camera_OEM'];R,p=joint(yaw,pitch)
    A=R@(B[:,:3]@CAM_END+B[:,3])+p
    ta=R@B[:,:3]@np.array([0,0,1]);tw=R@B[:,:3]@np.array([0,1,0])
    te=np.array([0.,0.,-1.])
    p0=A+4.8*ta;p3=GUIDE-4.*te
    f=fixed();Lf=65.5+54.9-(2-np.pi/2)*28.
    target=290-Lf-8.8
    t=np.linspace(0,1,161)[:,None]
    def curve(k):
        p1=p0+.988*k*ta;p2=p3-1.012*k*te
        c=(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
        d=3*(1-t)**2*(p1-p0)+6*t*(1-t)*(p2-p1)+3*t*t*(p3-p2)
        dd=6*(1-t)*(p2-2*p1+p0)+6*t*(p3-2*p2+p1)
        rr=np.linalg.norm(d,axis=1)**3/np.maximum(np.linalg.norm(np.cross(d,dd),axis=1),1e-10)
        L=np.trapezoid(np.linalg.norm(d,axis=1),x=t[:,0])
        return c,d,L,rr
    k=brentq(lambda k:curve(k)[2]-target,.2,145)
    c,d,L,rr=curve(k);path=np.vstack([A,c,GUIDE]);tangent=unit(np.vstack([ta,d,te]))
    # Parallel transport prevents an instantaneous twist at the parked guide.
    wide=[unit(tw-np.dot(tw,tangent[0])*tangent[0])]
    for u in tangent[1:]:
        v=wide[-1];wide.append(unit(v-np.dot(v,u)*u))
    wide=np.array(wide);goal=np.array([0.,1.,0.]);turn=np.arctan2(np.dot(np.cross(wide[-1],goal),te),np.dot(wide[-1],goal))
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];ss=np.clip((s-4.8)/(s[-1]-8.8),0,1);ss=ss*ss*(3-2*ss)
    wide=Rotation.from_rotvec(tangent*(turn*ss[:,None])).apply(wide)
    full=np.vstack([path,f[1:]]);orient=np.vstack([wide,np.tile(goal,(len(f)-1,1))])
    tang=np.vstack([tangent,unit(np.gradient(f,axis=0))[1:]]);normal=unit(np.cross(tang,orient))
    return full,orient,normal,dict(yaw=yaw,pitch=pitch,mm_wolne=L+8.8+Lf,mm_stale=Lf,mm_ruchome=L+8.8,R_srodka_min=min(14.,float(rr.min())),R_ruchome_min=float(rr.min()),skret_wstegi_stopnie=float(np.degrees(turn)),punkt_kamery=A.tolist())
def band(points,width_vec,normal,width=WIDTH,thick=1.8):
    from mesh_core import clean
    v=np.vstack([points+width_vec*w+normal*h for w,h in [(-width/2,-thick/2),(width/2,-thick/2),(width/2,thick/2),(-width/2,thick/2)]])
    n=len(points);f=[]
    def quad(a,b,c,d):f.extend([[a,b,c],[a,c,d]])
    for i in range(4):
        j=(i+1)%4
        for k in range(n-1):quad(i*n+k,j*n+k,j*n+k+1,i*n+k+1)
    quad(0,3*n,2*n,n);quad(n-1,2*n-1,3*n-1,4*n-1)
    return clean(v,f)
if __name__=='__main__':
    out=Path(sys.argv[1]); rows=[]
    for y in range(-20,21,5):
        for p in range(-10,11,5):
            pts,w,n,r=sample(y,p);rows.append(r)
    (out/'csi-bilans.json').write_text(json.dumps(rows,indent=2))
    print('min radius',min(r['R_srodka_min'] for r in rows),'max twist',max(abs(r['skret_wstegi_stopnie']) for r in rows))



