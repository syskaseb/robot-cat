"""Normal wall shots on the reopened shell, and sagittal/cheek stations.
First material intervals only. Samples crossing a functional attachment or a
mate must not be mistaken for the nominal thin wall."""
from pathlib import Path
import csv,json,sys,numpy as np
from mesh_core import readmesh

def run(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    parts={n:readmesh(folder/(n+'.npz')) for n in ('Maska','Potylica','Nos')}
    def hit(m,a,b):return m.ray_cast(np.asarray(a,dtype=float),np.asarray(b,dtype=float))
    walls=[]
    for n,label,y,z in [
        ('Maska','czoło',0,218),('Maska','policzek L',63,165),('Maska','policzek P',-63,165),
        ('Maska','poduszka L',26,146),('Maska','poduszka P',-26,146),('Maska','broda',0,125),
        ('Potylica','muszla L',65,284),('Potylica','muszla P',-65,284)]:
        m=parts[n];h=hit(m,[-356,y,z],[-95,y,z]);a=h[0];p=np.array(a.position);norm=np.array(a.normal);norm/=np.linalg.norm(norm)
        if norm[0]>0:norm=-norm
        k=hit(m,p+norm*.09,p-norm*42)
        if len(k)<2:raise ValueError((n,label))
        b=np.array(k[1].position);walls.append(dict(element=n,stacja=label,od_xyz=p.tolist(),do_xyz=b.tolist(),mm=float(np.linalg.norm(b-p))))
    for x,y in [(-149,-14),(-152,-9),(-160,0),(-176,31)]:
        m=parts['Potylica'];a=hit(m,[x,y,340],[x,y,140])[0];p=np.array(a.position);v=np.array(a.normal);v/=np.linalg.norm(v)
        if v[2]<0:v=-v
        k=hit(m,p+v*.1,p-v*37)
        if len(k)>1:walls.append(dict(element='Potylica',stacja='dach nad przejściem CSI',od_xyz=p.tolist(),do_xyz=list(k[1].position),mm=float(np.linalg.norm(np.array(k[1].position)-p))))
    (out/'probki-sciany.json').write_text(json.dumps(walls,ensure_ascii=False,indent=2),encoding='utf8')
    with (out/'przekroje-pyszczka.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['Y_mm','Z_mm','najbardziej_przednie_X_mm','czesc'])
        for z in np.arange(107,173,1.):
            for y in [0,5,10,15,20,25,30,35,40,45,50]:
                xs=[]
                for n in ('Maska','Nos'):
                    hits=hit(parts[n],[-335,y,z],[-165,y,z])
                    if hits:xs.append((hits[0].position[0],n))
                if xs:
                    x,n=min(xs);w.writerow([y,z,round(x,4),n])
    print([(r['stacja'],round(r['mm'],3)) for r in walls])
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))

