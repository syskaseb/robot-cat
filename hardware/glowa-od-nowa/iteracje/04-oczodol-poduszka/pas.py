"""Measure the physically painted surface and its visibility on the reopened assembly."""
from pathlib import Path
import json,sys,zipfile
from xml.etree import ElementTree as ET
import numpy as np
from mesh_core import readmesh
from head_parts import eye_coordinate

def inspect(model,folder,out):
    parts={n:readmesh(folder/(n+'.npz')) for n in ('Maska','Oko_Cam','Oko_ToF','Nos','Potylica')}
    views={'front':[-1,0,0],'skos_ToF':[-.80,-.58,.155],'skos_Cam':[-.80,.58,.155]}
    result={}
    with zipfile.ZipFile(model) as z:
        root=ET.fromstring(z.read('Document.xml'))
        for eye in ('Cam','ToF'):
            name='Oko_'+eye;B,q,_=eye_coordinate(eye)
            tag=root.find("ObjectData/Object[@name='%s']/Properties/Property[@name='Wykonczenie']/ColorList"%name)
            raw=z.read(tag.get('file'))
            col=np.frombuffer(raw,offset=4,dtype=np.uint8).reshape(-1,4)[:,[3,2,1]]
            mesh=np.load(folder/(name+'.npz'))
            tri=(mesh['v'][mesh['f']].astype(float)-q)@B
            cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            amber=(col==[171,110,53]).all(1)
            p={'kolory_RGB':np.unique(col,axis=0).tolist(),'bursztynowe_trojkaty':int(amber.sum()),
               'pole_powloki_mm2':round(float(np.linalg.norm(cross[amber],axis=1).sum()/2),3),
               'pole_rzutu_mm2':round(float(-cross[amber,0].sum()/2),3),'widoczny_srodek_pasa_probek':{}}
            pts=[]
            for t in np.arange(180)*np.pi/90:
                yz=np.array([20.75*np.cos(t),17.25*np.sin(t)])
                a,b,c=tri[:,0,1:],tri[:,1,1:],tri[:,2,1:]
                def det(i,j):return i[:,0]*j[:,1]-i[:,1]*j[:,0]
                den=det(b-a,c-a)
                ok=abs(den)>1.e-10
                s=det(yz-a,c-a)/np.where(ok,den,1);v=det(b-a,yz-a)/np.where(ok,den,1)
                hit=ok&(s>=0)&(v>=0)&(s+v<=1)
                idx=np.flatnonzero(hit)
                u=tri[:,0,0]+s*(tri[:,1,0]-tri[:,0,0])+v*(tri[:,2,0]-tri[:,0,0])
                first=idx[np.argmin(u[idx])]
                if not amber[first]:raise ValueError((eye,'przerwa koloru',t))
                pts.append(q+B@np.r_[u[first],yz])
            for n,d in views.items():
                axis=np.array(d,dtype=float);axis/=np.linalg.norm(axis)
                visible=sum(not any(part.ray_cast(p+200*axis,p+.06*axis) for part in parts.values()) for p in pts)
                p['widoczny_srodek_pasa_probek'][n]=visible
            result[eye]=p
    out.write_text(json.dumps(result,indent=2),encoding='utf8');print(result,flush=True)
if __name__=='__main__':inspect(*map(Path,sys.argv[1:4]))
