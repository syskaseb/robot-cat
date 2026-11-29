from pathlib import Path
import json,sys
import numpy as np
from profil import measure,reference,parts
from rejestracja import POSES,run as register
def run(pkg,base,read,out):
    d={'Ola':reference(pkg)}
    d['czulosc_progu_rysunku']={}
    for threshold in (100,125,150):
        r=reference(pkg,threshold)
        d['czulosc_progu_rysunku'][str(threshold)]={k:r[k] for k in ('G','N','GN_deg','glebokosc42')}
    for tag,folder in [('I5',base),('I6',read)]:
        register(base,folder,out/('rejestracja-'+tag+'.json'))
    ref=json.loads((out/'rejestracja-I5.json').read_text())
    for tag,folder in [('I5',base),('I6',read)]:
        m=parts(folder,base);data={}
        for y,p in POSES:
            key=f'{y}_{p}';r=measure(m,y,p,np.array(ref[key]['kotwa']))
            e=np.array([[a[1][0]-b[1][0],a[2][0]-b[2][0]] for a,b in zip(r['rows'],d['Ola']['rows'])])
            r['MAE_przod_26_61']=float(abs(e[:,0]).mean())
            i=np.array([28<=a[0]<=46 for a in r['rows']]);r['MAE_tyl_28_46']=float(abs(e[i,1]).mean())
            if key not in ('17_4','0_0'):r.pop('rows')
            data[key]=r
        d[tag]=data
    (out/'profile.json').write_text(json.dumps(d,indent=1),encoding='utf8')
    for k in ('0_0','17_4'):print(k,[(n,round(d[n][k]['GN_deg'],2),round(d[n][k]['MAE_przod_26_61'],3),round(d[n][k]['glebokosc42'],2))for n in ('I5','I6')])
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
