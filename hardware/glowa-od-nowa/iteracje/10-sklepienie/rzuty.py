"""Compare registered source traces with the isolated, reopened shells and eyes."""
from pathlib import Path
import json,sys
import numpy as np
from profil import measure,parts,reference
from rejestracja import run as register
def run(pkg,base,new,out):
    before=out/'kotwy-I9.json';after=out/'kotwy-I10.json'
    register(base,base,before);register(base,new,after)
    anchors=json.loads(before.read_text())
    result={'Ola':reference(pkg),'zakres_progu_100_150':{}}
    for thresh in (100,150):
        s=reference(pkg,thresh);result['zakres_progu_100_150'][str(thresh)]={k:s[k] for k in ('glebokosc42','styczne_deg')}
    for label,folder in [('I9',base),('I10',new)]:
        ms=parts(folder,base);result[label]={}
        for a,p in [(0,0),(12,0),(17,4),(22,6)]:
            key=f'{a}_{p}';s=measure(ms,a,p,np.asarray(anchors[key]['kotwa']))
            errs=np.array([[r[1][0]-t[1][0],r[2][0]-t[2][0]] for r,t in zip(s['rows'],result['Ola']['rows'])])
            y=np.array([r[0] for r in s['rows']])
            s['MAE']={k:np.abs(errs[(y>=lo)&(y<=hi)]).mean(0).tolist() for k,(lo,hi) in
                      [('sklepienie_v28_34',(28,34)),('widoczny_tyl_v28_46',(28,46)),('czolo_v30_35',(30,35))]}
            r=s['rows'][64];s['v42_blad_przod_tyl']=errs[64].tolist()
            if key not in ('0_0','17_4'):s.pop('rows')
            result[label][key]=s
    (out/'obrysy.json').write_text(json.dumps(result,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
