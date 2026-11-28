"""Save the exact arc definitions in world millimetres alongside FreeCAD's three-point arcs."""
from pathlib import Path
import csv,json,sys
import numpy as np
from head_profiles import make_sketch,ear_rails,SS,SF,EX,EZ,wx,wz
from layout_parts import placements

def make(out,ref,native):
    source=json.loads(ref.read_text(encoding='utf-8-sig'))
    sketches=make_sketch(source['rzuty'])
    profiles={};rows=[];planes={}
    def record(name,group,edges,px):
        prior=None
        for i,e in enumerate(edges):
            def coordinates(pt):
                x,y=pt
                return [float(wx(x)),float(wz(y))] if px else [float(x),float(y)]
            points=[coordinates(v) for v in e.points(3)]
            kind=e.kind;center=[None,None];r=None;start=None;stop=None
            if kind=='arc':
                center=coordinates(e.p[0]);r=e.p[1,0]*(SS if px else 1.)
                start=e.p[1,1]*(-1 if px else 1.);stop=e.p[2,0]*(-1 if px else 1.)
            ta,tb=e.tangents();gap=None;turn=None
            if prior is not None:
                gap=float(np.linalg.norm(e.ends()[0]-prior.ends()[1])*(SS if px else 1))
                dot=np.dot(ta,prior.tangents()[1]);det=ta[0]*prior.tangents()[1][1]-ta[1]*prior.tangents()[1][0]
                turn=float(np.degrees(np.arctan2(abs(det),dot)))
                if gap>1.e-6 or turn>1.e-5:raise ValueError((name,i,gap,turn))
            first_angle=float(np.degrees(np.arctan2(ta[1]*(-1 if px else 1),ta[0])))
            label=f'{group}{i+1:02d}';profiles[name].append(dict(rodzaj=kind,punkty=points,etykieta=label))
            row=[name,label,planes[name],kind,*points[0],*points[-1],*center,r,start,stop,first_angle,gap,turn]
            rows.append(row);prior=e
    for name,curves in sketches.items():
        profiles[name]=[];planes[name]='XZ'
        if isinstance(curves,tuple):
            record(name,'P',curves[0],True);record(name,'T',curves[1],True)
        else:record(name,'A',curves,True)
    for name,curves in ear_rails().items():
        profiles[name]=[]
        planes[name]='lokalna_glebokosc_Z' if 'glebokosc' in name else 'YZ'
        record(name,'U',curves,False)
    m=json.loads((native/'manifest.json').read_text())
    out.write_text(json.dumps(dict(szkice=profiles,plaszczyzny=planes,SS=SS,SF=SF,EX=EX,EZ=EZ,
         pozowanie={n:a.tolist() for n,a in placements(m).items()},zrodlo_pdf=source['zrodlo'],
         nominalne_luki=source['rzuty']['bok']['luki']),ensure_ascii=False,indent=2),encoding='utf8')
    with out.with_name('geometria-mm.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';');w.writerow('szkic odcinek osie rodzaj start_u_mm start_Z_mm koniec_u_mm koniec_Z_mm srodek_u_mm srodek_Z_mm R_mm start_deg koniec_deg styczna_start_deg szczelina_poprzedni_mm zmiana_stycznej_poprzedni_deg'.split())
        w.writerows([[f'{v:.8f}' if isinstance(v,(float,np.floating)) else v for v in row] for row in rows])
if __name__=='__main__':make(*map(Path,sys.argv[1:4]))
