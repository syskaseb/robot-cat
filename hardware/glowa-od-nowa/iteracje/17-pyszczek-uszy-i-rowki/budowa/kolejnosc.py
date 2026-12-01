"""Prove the terminal clamping contact and the loose-mask assembly sequence."""
from pathlib import Path
import numpy as np,json,sys
from mesh_core import readmesh
from montaz import translation
from rygiel import swept
from osadzenie import R
from stok import TO_WORLD
from stock_fit import collision

def run(folder,report,out):
    allparts={n:readmesh(folder/(n+'.npz')) for n in ('Jarzmo','Maska','Nos','Rygiel_nosa','Oko_Cam','Oko_ToF')}
    traj=json.loads(report.read_text('utf8'));jar=allparts['Jarzmo'];mask=allparts['Maska']
    e1={}
    for n in ('Oko_Cam','Oko_ToF'):
        e1[n]=translation(allparts[n],allparts['Nos'],-R@TO_WORLD[:,0],62.)
    s=swept(jar,[0,0,0],[.06,0,0])
    rows=[(k,n,a) for k,v in traj['przebieg'].items() for n,a in v.items()]
    assert len(rows)==5*19 and all('kolizje_mm_mm3' not in a for _,_,a in rows)
    low=[]
    for k,n,a in rows:
        if 'ciagly_ruch' in a:
            assert not a['ciagly_ruch']['nierozstrzygniete'] and a['koniec_mm3']<1.e-5
            low.append([a['ciagly_ruch']['dolna_granica_mm'],k,n,a['odsun_start_mm']])
        else:low.append([a['luz_rzut_YZ_mm'],k,n,0.])
    proof={'osobna_maska_wsuw_nosa_wobec_opraw':e1,
           'zlozona_maska_najazd_X_mm':traj['droga_przed_maski_mm'],'liczba_par':len(rows),
           'najmniejszy_dodatni_luz_pozostalych_par':min(q for q in low if q[1:3]!=['Maska','Jarzmo']),
           'docisk_maski_do_jarzma':{'ostatnie_mm':.06,'objetosc_sweep_jarzma_mm3':s.volume(),'styk_mm3':collision(s,mask),'luz_w_pozie_mm':mask.min_gap(jar,.2),'luz_przy_odsuwie_006_mm':mask.min_gap(jar.translate([.06,0,0]),.2)}}
    assert proof['docisk_maski_do_jarzma']['styk_mm3']<1.e-5
    out.write_text(json.dumps(proof,indent=2,ensure_ascii=False),encoding='utf8')
    print(proof['najmniejszy_dodatni_luz_pozostalych_par'],proof['docisk_maski_do_jarzma'],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
