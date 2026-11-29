"""Four horizontal cuts, fixed eye registration on the original dimension board."""
from pathlib import Path
import json,sys
import numpy as np
from przekroj import section,mesh,HEIGHTS
def measure(base,new,out):
    E=218*260/740
    rows=[]
    for v,z,ola in zip(range(53,57),HEIGHTS,(1.8736,1.7733,1.6416,1.4655)):
        row={'v':v,'Z_mm':z,'Ola_E':ola}
        for where,tag in [(base,'I4'),(new,'I5')]:
            values={}
            for name in ('Potylica','Oslona_Yaw','Maska','Kolnierz_staly'):
                s=section(mesh(where/(name+'.npz')),z).reshape(-1,2)
                a=s[np.argmin(s[:,1])];b=s[np.argmax(s[:,1])]
                values[name]={'minus_XY_mm':a.round(4).tolist(),'plus_XY_mm':b.round(4).tolist(),'szerokosc_mm':round(b[1]-a[1],4),'E':round((b[1]-a[1])/E,5)}
            row[tag]=values
        rows.append(row)
    slope={tag:round(100*(1-rows[-1][tag]['Potylica']['E']/rows[0][tag]['Potylica']['E']),2) for tag in ('I4','I5')}
    slope['Ola']=round(100*(1-rows[-1]['Ola_E']/rows[0]['Ola_E']),2)
    out.write_text(json.dumps({'E_mm_w_rejestracji':E,'E_px_rysunku':21,'niepewnosc_E_px':2,'zwezenie_procent':slope,'rzedy':rows},indent=2),encoding='utf8')
if __name__=='__main__':measure(*map(Path,sys.argv[1:4]))
