"""Remeasure both released models directly from their bed-oriented STL files."""
import json
import argparse
from pathlib import Path
import numpy as np
import trimesh


def triangles(folder):
    transforms=json.loads((folder/'orientacje.json').read_text(encoding='utf-8-sig'))
    faces=[]
    for name in ('Maska','Potylica'):
        t=np.asarray(transforms[name]['macierz_na_stol'])
        obj=trimesh.load_mesh(folder/(name+'.stl'),process=False)
        faces.append((obj.triangles-t[:,3])@t[:,:3])
    return np.concatenate(faces)


def front(vertices):
    return (vertices[:,[1,2]]-[0,189.675])*(-21/(218*260/740))+[30,39]


def oblique(vertices):
    yaw,pitch=np.radians([17,4])
    d=np.array([-np.sin(yaw)*np.cos(pitch),-np.cos(yaw)*np.cos(pitch),np.sin(pitch)])
    h=np.cross([0,0,1],d)
    h/=np.linalg.norm(h)
    up=np.cross(d,h)
    return ((vertices-[-255.85,-40,190])@np.stack([h,-up]).T-[4.125,.125])/(80/21*34.75/33.5)+[24,41]


def tips(projection):
    cap=projection[projection[:,1]<projection[:,1].min()+.06]
    return [round((cap[:,0].min()+cap[:,0].max())/2,3),round(projection[:,1].min(),3)]


def measure(folder):
    tri=triangles(folder)
    v=tri.reshape(-1,3)
    roots={}
    for sign,key in ((-1,'blizszy'),(1,'dalszy')):
        ear=v[(v[:,1]*sign>0)&(v[:,2]>270)]
        roots[key]={'front_px':tips(front(ear)),'skos_px':tips(oblique(ear))}
    projected=front(v).reshape(-1,3,2)
    widths={}
    for row in [9,10,12,14,16,18]:
        active=projected[(projected[:,:,1].min(1)<=row)&(projected[:,:,1].max(1)>row)]
        us=[]
        for i,j in ((0,1),(1,2),(2,0)):
            a,b=active[:,i],active[:,j]
            ok=(a[:,1]>row)!=(b[:,1]>row)
            a,b=a[ok],b[ok]
            us.extend(a[:,0]+(b[:,0]-a[:,0])*(row-a[:,1])/(b[:,1]-a[:,1]))
        u=np.asarray(us)
        widths[row]=np.round([np.ptp(u),u[u>30].min()-u[u<30].max()],2).tolist()
    return {'czubki':roots,'szerokosc_i_przerwa_front_px':widths}


if __name__=='__main__':
    here=Path(__file__).resolve().parent
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--i1',type=Path,default=here.parent/'01-dol-glowy/STL')
    p.add_argument('--i2',type=Path,default=here/'STL')
    a=p.parse_args()
    print(json.dumps({'I1':measure(a.i1),'I2':measure(a.i2)},indent=2))
