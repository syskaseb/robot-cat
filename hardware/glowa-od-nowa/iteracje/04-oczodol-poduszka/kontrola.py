"""Check the reopened solids and the measured, registered oblique facial section."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from mesh_core import readmesh
from head_parts import eye_coordinate, transform, local_field

def volume(a,b):
    return round(abs((a^b).volume()),6)

def ray(m,u,v):
    d=np.array([-.80,-.58,.155]);d/=np.linalg.norm(d)
    h=np.cross([0,0,1],d);h/=np.linalg.norm(h);up=np.cross(d,h)
    px,py=(np.array([u,v])-[244.38281647001497,23.90104764888096])/.27223556437297697
    at=np.array([-228.,0,209])+(px-380)*260/740*h+(370-py)*260/740*up
    hits=m.ray_cast(at+200*d,at-200*d)
    return hits[0] if hits else None

def check(before,after,path):
    report={}
    for label,folder in [('I3',before),('I4',after)]:
        m=readmesh(folder/'Maska.npz')
        record={'przekroje':{},'stok':{},'oprawy':{},'wsuw_mm3':{},'pole_mm3':{}}
        for u in (347,352,357,362):
            scan=np.arange(160.8,178.1,.25)
            hits=[ray(m,u,v) for v in scan]
            depth=np.array([h.distance*400 for h in hits]) if max(h.distance for h in hits)<1 else np.array([h.distance for h in hits])
            curve=gaussian_filter1d(depth,3)
            slope=np.gradient(curve,scan)
            bend=np.gradient(slope,scan)
            valid=(scan>=163)&(scan<=174)
            idx=np.flatnonzero(valid)[np.argmax(bend[valid])]
            record['przekroje'][u]={'y_zmiany_nachylenia':round(float(scan[idx]),2),'glebokosc_wzdluz_widoku_mm':np.round(depth,3).tolist(),'y0':160.8,'krok_px':.25}
        visible={'Maska':m,'Nos':readmesh(folder/'Nos.npz'),
                 'Oko_Cam':readmesh(folder/'Oko_Cam.npz'),'Oko_ToF':readmesh(folder/'Oko_ToF.npz')}
        for u,v in [(336,159),(333,161),(330,164),(326,166),(323,168),(322,169)]:
            hits=[(hit.distance,n,hit) for n,obj in visible.items() if (hit:=ray(obj,u,v))]
            if hits:
                _,n,hit=min(hits,key=lambda a:a[0])
                record['stok'][str((u,v))]={'czesc':n,'xyz':np.round(hit.position,3).tolist(),
                                            'normalna':np.round(hit.normal,3).tolist()}
        walls=[]
        for eye in ('Cam','ToF'):
            B,q,_=eye_coordinate(eye);sign=np.sign(q[1])
            eye_part=readmesh(folder/('Oko_'+eye+'.npz'))
            field=transform(local_field(eye),B,q)
            record['pole_mm3'][eye]=[volume(m,field),volume(eye_part,field)]
            gaps=[];lo=[];hi=[]
            for a in np.linspace(0,2*np.pi,180,endpoint=False):
                for ri,(ry,rz) in enumerate([(19.5,16),(22,18.5)]):
                    p=q+B@np.array([0,ry*np.cos(a),rz*np.sin(a)])
                    hits=eye_part.ray_cast(p-45*B[:,0],p+27*B[:,0])
                    if not hits:raise ValueError(('pas',eye,a))
                    (lo if ri==0 else hi).append(np.dot(hits[0].position-p,B[:,0]))
                gaps.append(np.hypot(2.5*np.cos(a),2.5*np.sin(a)))
            record['oprawy'][eye]={'probki_na_obu_elipsach':len(lo)+len(hi),'zakres_osiowy_wew_mm':[min(lo),max(lo)],'zakres_osiowy_zew_mm':[min(hi),max(hi)]}
            for a in np.radians(np.arange(-155.,-19.,4)):
                for r in np.arange(1.06,2.44,.055):
                    p=q+B@np.array([0,sign*25.05*r*np.cos(a),21.15*r*np.sin(a)])
                    hits=m.ray_cast(p-60*B[:,0],p+45*B[:,0])
                    if not hits:continue
                    hit=hits[0];norm=np.asarray(hit.normal);pos=np.asarray(hit.position)
                    if pos[2]<142 or abs(pos[1])<2:continue
                    cross=m.ray_cast(pos+.01*norm,pos-35*norm)
                    if len(cross)>=2:walls.append([np.linalg.norm(cross[1].position-pos),*pos])
        record['sciana_min_mm_xyz']=np.round(min(walls,key=lambda l:l[0]),4).tolist()
        record['sciana_liczba_probek']=len(walls)
        for name,d,travel in [('Oko_Cam',-eye_coordinate('Cam')[0][:,0],38),('Oko_ToF',-eye_coordinate('ToF')[0][:,0],38),('Nos',[-1,0,0],25),('Rygiel_nosa',[0,1,0],20)]:
            part=readmesh(folder/(name+'.npz'))
            record['wsuw_mm3'][name]=max(volume(m,part.translate(np.array(d)*t)) for t in np.linspace(0,travel,29))
        for n in ('Jarzmo','Potylica'):
            record['wsuw_mm3'][n]=volume(m,readmesh(folder/(n+'.npz')))
        report[label]=record
        path.write_text(json.dumps(report,indent=2),encoding='utf8')
        print(label,{k:v for k,v in record.items() if k in ['wsuw_mm3','pole_mm3','sciana_min_mm_xyz']},flush=True)
if __name__=='__main__':check(*map(Path,sys.argv[1:4]))
