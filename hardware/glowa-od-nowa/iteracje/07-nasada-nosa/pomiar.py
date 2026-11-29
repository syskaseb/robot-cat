"""Compare same sagittal intersections, two strict side silhouettes and the source registration."""
from pathlib import Path
import json,sys
import numpy as np
from sekcja import line
from profil import measure,parts,reference

def run(pkg,base,after,out):
    i6=pkg/'iteracje/06-profil';r=json.loads((i6/'rejestracja-I6.json').read_text())
    src=reference(pkg);data={'Ola':{k:src[k]for k in ['G','N','GN_deg','glebokosc42']}}
    z=np.arange(168.,197.01,.5)
    for label,folder in [('I6',base),('I7',after)]:
        d={'przekroje':{},'rzuty':{}}
        m=parts(folder,base);v,f=m['Maska']
        for y in (-9,-6,-3,0,3,6,9):
            x=line(v,f,y,z)
            # One mm chord centered on each reported height.
            t=np.degrees(np.arctan2(1.,x[2:]-x[:-2]));h=z[1:-1];i=(h>=178)&(h<=193)
            extra=np.abs(np.diff(t[i])).sum()-abs(t[i][-1]-t[i][0])
            d['przekroje'][str(y)]={'Z':h.tolist(),'X':x[1:-1].tolist(),'styczna_deg':t.tolist(),'nadmiar_obrotu_178_193_deg':round(extra,3)}
        for a,p in [(0,0),(17,4)]:
            key=f'{a}_{p}';s=measure(m,a,p,np.asarray(r[key]['kotwa']))
            s['MAE_przedniego_obrysu_px']=float(np.mean([abs(u[1][0]-v[1][0])for u,v in zip(s['rows'],src['rows'])]))
            d['rzuty'][key]=s
        data[label]=d
    out.write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
