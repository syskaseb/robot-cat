"""Exact first triangle on the original orthographic ray just inside the isolated rear outline."""
from pathlib import Path
import json,sys,numpy as np
from profil import S,frame
def run(scene,changed,out):
    traces=json.loads((out/'obrysy.json').read_text())['I10'];result={}
    for label,a,p in [('0_0',0,0),('17_4',17,4)]:
        F=frame(a,p);direction=-np.cross(F[0],F[1]);rows=[]
        for v,left,right in traces[label]['rows']:
            if v in (28,30,32,34,36,38,40,42,44,46):
                ray=(np.array(right[2])-F[0]*.38*S)@F.T
                rows.append(dict(v=v,uv_mm=ray.tolist(),obrys_wydruku=right[1],bliskosc=-1e6))
        for path in scene.glob('*.npz'):
            if (changed/path.name).exists():path=changed/path.name
            data=np.load(path);xyz=data['v'].astype(float);uv=xyz@F.T
            lo,hi=uv.min(0),uv.max(0)
            active=[r for r in rows if np.all(lo<=r['uv_mm']) and np.all(hi>=r['uv_mm'])]
            if not active:continue
            faces=data['f'];tri=uv[faces];depth=xyz@direction
            u=tri[:,1]-tri[:,0];w=tri[:,2]-tri[:,0]
            def det(x,y):return x[:,0]*y[:,1]-x[:,1]*y[:,0]
            denominator=det(u,w);denominator[abs(denominator)<1e-13]=np.nan
            for row in active:
                diff=row['uv_mm']-tri[:,0];b=det(diff,w)/denominator;c=det(u,diff)/denominator
                hit=(b>=0)&(c>=0)&(b+c<=1)
                if hit.any():
                    z=depth[faces[hit]];d=z[:,0]+b[hit]*(z[:,1]-z[:,0])+c[hit]*(z[:,2]-z[:,0])
                    maximum=float(d.max())
                    if maximum>row['bliskosc']:row.update(bliskosc=maximum,pierwsza_powierzchnia_zlozenia=path.stem)
        result[label]=rows
    (out/'widoczny-tyl.json').write_text(json.dumps(result,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
