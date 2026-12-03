"""Two tangent arcs surrounding one straight run. Preserve the existing
entry tangent and all cable behind the moving roof. Radius is solved from
the length between the real camera exit and that occupied entry."""
import numpy as np
from scipy.optimize import brentq,least_squares
from scipy.spatial.transform import Rotation
from neck_fit import joint
from cable import sample as original,unit
def fit(A,B,ta,tb,R):
    span=B-A;d=unit(span)
    for it in range(90):
        ka=R*np.sqrt(max(0,(1-ta@d)/(1+ta@d)));kb=R*np.sqrt(max(0,(1-tb@d)/(1+tb@d)))
        vec=span-ka*ta-kb*tb;last=d;d=unit(vec)
        if np.linalg.norm(d-last)<1e-10:break
    ca=np.arccos(np.clip(ta@d,-1,1));cb=np.arccos(np.clip(tb@d,-1,1));L=np.linalg.norm(vec)-ka-kb
    return d,ca,cb,L,R*(ca+cb)+L
def arc(A,u,v,R):
    ang=np.arccos(np.clip(u@v,-1,1));a=np.linspace(0,ang,max(7,int(ang*85)))[:,None]
    n=unit(v-u*(u@v));return A+R*(np.sin(a)*u+(1-np.cos(a))*n),np.cos(a)*u+np.sin(a)*n
def solve(yaw,pitch,shift,at):
    old,wide,norm,r=original(yaw,pitch);T,off=joint(yaw,pitch);A=old[0]+T@[-shift,0.,0.]
    ta=unit(old[1]-old[0]);te=unit(old[at+1]-old[at-1]);start=A+4.8*ta;end=old[at]
    length=np.linalg.norm(np.diff(old[1:at+1],axis=0),axis=1).sum()
    def f(R):return fit(start,end,ta,te,R)
    # The first common tangent shrinks to zero when the two arcs meet.
    hi=1.
    while hi<120 and f(hi)[3]>0 and f(hi)[4]<length:hi*=1.16
    if f(hi)[3]<0:hi=brentq(lambda R:f(R)[3],.1,hi)
    if f(hi)[4]<length:return None
    R=brentq(lambda R:f(R)[4]-length,.05,hi);d,ca,cb,L,total=f(R)
    a,atg=arc(start,ta,d,R);b,btg=arc(a[-1]+L*d,d,te,R)
    assert np.linalg.norm(end-b[-1])<.001
    P=np.vstack([A,a,b]);tan=np.vstack([ta,atg,btg])
    ws=[wide[0]]
    for v in tan[1:]:ws.append(unit(ws[-1]-(ws[-1]@v)*v))
    ws=np.array(ws);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    a=np.clip((s-4.8)/(s[-1]-4.8),0.,1.);a=a*a*(3-2*a)
    goal=unit(wide[at]-te*(te@wide[at]));ang=np.arctan2(np.cross(ws[-1],goal)@te,ws[-1]@goal)
    ws=Rotation.from_rotvec(tan*(ang*a)[:,None]).apply(ws)
    p=old[at:162];e=np.diff(p,axis=0);u,v=e[:-1],e[1:]
    rr=np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)*np.linalg.norm(u+v,axis=1)/(2*np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1e-10))
    return np.vstack([P,old[at+1:]]),np.vstack([ws,wide[at+1:]]),np.vstack([unit(np.cross(tan,ws)),norm[at+1:]]),dict(yaw=yaw,pitch=pitch,R_nowy_min=R,R_ruchome_min=min(R,rr.min()),mm_wolne=r['mm_wolne'],mm_stale=r['mm_stale'],punkt_kamery=A.tolist(),punkt_przejscia=end.tolist(),dlugosc_prostej=L,skret_stopnie=float(np.degrees(ang)))
if __name__=='__main__':
    for y,p in [(-20,-10),(0,-5),(0,0),(20,10),(20,-10)]:
        print(y,p,[(i,None if a is None else round(a[3]['R_ruchome_min'],2)) for i in [100,109,117,127,137] for a in [solve(y,p,11.5,i)]])
