from pathlib import Path
import numpy as np,json,hashlib,sys
from mesh_core import readmesh
import shutil
import subprocess,re
def run(a,b,film,out):
    data={}
    for name,p in [('V1',a),('V1b',b)]:
        cap=np.load(p/'Nos.npz')['v'];z0=float(cap[(cap[:,0]<-280.)&(abs(cap[:,1])<2.),2].min())
        mask=readmesh(p/'Maska.npz');rows=[]
        for d in [.6,1.,1.5,2.,3.,4.,5.,6.,7.,8.]:
            z=z0-d
            def hit(y):return mask.ray_cast([-345.,y,z],[-228.,y,z])[0]
            x=np.array([hit(y).position[0] for y in [-1.5,0,1.5]])
            w=[]
            for y in [-1.1,-.55,0,.55,1.1]:
                h=hit(y);start=np.array(h.position);n=np.array(h.normal);n=n/np.linalg.norm(n)
                behind=mask.ray_cast(start-.002*n,start-65*n)
                w.append(float(np.linalg.norm(behind[0].position-start)))
            rows.append(dict(ponizej_nosa_mm=d,srodek_minus_srednia_bokow_mm=float(x[1]-.5*(x[0]+x[2])),scianki_po_normalnej_mm=w))
        data[name]=dict(sekcje=rows,min_piec_razy_dziesiec_mm=min(min(k['scianki_po_normalnej_mm']) for k in rows))
    exe=sys.argv[5] if len(sys.argv)>5 else shutil.which('ffmpeg')
    proc=subprocess.run([exe,'-hide_banner','-v','error','-i',str(film),'-map','0:v:0','-f','framemd5','-'],capture_output=True,check=True)
    lines=proc.stdout.decode().splitlines();frames=[line.split(',')[-1].strip() for line in lines if line and not line.startswith('#')]
    assert len(frames)==216 and len(set(frames))>200
    data['film']=dict(klatki=len(frames),rozne=len(set(frames)),pierwsza_md5=frames[0],srodkowa_md5=frames[len(frames)//2],ostatnia_md5=frames[-1],naglowek=[k for k in lines if k.startswith('#tb') or k.startswith('#dimensions')])
    out.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    print(data['film']);print(data['V1b']['min_piec_razy_dziesiec_mm'])
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
