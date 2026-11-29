"""Guided sagittal loft across the exposed bridge. CAD dimensions are in millimetres."""
from pathlib import Path
import sys,json,numpy as np
from scipy.interpolate import RegularGridInterpolator
from arc_design import biarc
from sekcja import line
from model import fade
from triangulacja import clean

def construct(part,out):
    m=np.load(part);v=m['v'].astype(float);f=m['f']
    z0,z1=165.5,199.5
    z=np.linspace(z0,z1,273);ys=np.arange(0.,14.01,.5)
    old=[];new=[];records=[]
    for y in ys:
        sample=np.r_[z0-.3,z,z1+.3]
        sec=(line(v,f,y,sample)+line(v,f,-y,sample))/2
        lo=(sec[3]-sec[0])/(sample[3]-sample[0]);hi=(sec[-1]-sec[-4])/(sample[-1]-sample[-4])
        from prowadnica import nose_rail
        edges=nose_rail(z0,sec[1],lo,z1,sec[-2],hi)
        a=np.concatenate([e.points(321) for e in edges])
        if np.any(np.diff(a[:,0])<-.00001):raise ValueError(y)
        goal=np.interp(z,a[:,0],a[:,1])
        old.append(sec[1:-1]);new.append(goal)
        records.append({'Y':y,'luki':[{'typ':e.kind,'parametry':e.p.tolist()} for e in edges]})
    x,y,h=v.T;u=np.abs(y);at=np.column_stack([np.clip(u,0,14),np.clip(h,z0,z1)])
    prev=RegularGridInterpolator((ys,z),old)(at);target=RegularGridInterpolator((ys,z),new)(at)
    front=1-fade(6,15,x-prev)
    w=(1-fade(7.5,13.5,u))*front*(h>z0)*(h<z1)
    q=v.copy();q[:,0]+=(target-prev)*w
    changed=(np.abs(q[:,0]-x)>.0001)
    out.mkdir(parents=True,exist_ok=True)
    from wewnetrze import carry
    q=carry(v,q,f,prev)
    q,f=clean(q.astype('f'),f)
    np.savez_compressed(out/'Maska.npz',v=q,f=f)
    (out/'prowadnice.json').write_text(json.dumps(records,indent=1),encoding='utf8')
    print('vertices',changed.sum(),'dx at 0,4,7.5',[(s,round(float(np.min(np.array(new)[s]-old[s])),3),round(float(np.max(np.array(new)[s]-old[s])),3))for s in (0,8,15)])
if __name__=='__main__':construct(*map(Path,sys.argv[1:3]))
