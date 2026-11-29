import sys,json
from pathlib import Path
import numpy as np
from mesh_core import readmesh,box
from neck_fit import inv
from head_parts import transform,eye_coordinate,local_field
from stock_fit import collision
def run(base,trial,stock):
    old={n:readmesh(p) for p in base.glob('*.npz') if (n:=p.stem) in ('Maska','Nos','Rygiel_nosa','Potylica','Jarzmo','Oslona_Yaw','Kolnierz_staly','Oko_Cam','Oko_ToF')}
    new={n:readmesh(trial/(n+'.npz')) if (trial/(n+'.npz')).exists() else m for n,m in old.items()}
    targets={n:old[n] if n in old else readmesh(stock/(n+'.npz')) for n in ('Oslona_Yaw','Kolnierz_staly','H19_FrontFrame_Print','D24_FrontLowerShroud','D20_F0_Open_Adapter','MG92B_Head_pitch','D19D_YawSaddle')}
    checks={}
    for tag,m in [('I5',old),('I6',new)]:
        d={}
        for a,b in [('Maska','Potylica'),('Maska','Jarzmo'),('Potylica','Jarzmo'),('Nos','Maska'),('Nos','Rygiel_nosa'),('Maska','Rygiel_nosa'),('Maska','Oko_Cam'),('Maska','Oko_ToF')]:
            d[a+' / '+b]=round(collision(m[a],m[b]),6)
        for name,direction,tar,travel in [('Nos',[-1,0,0],['Maska'],25),('Rygiel_nosa',[0,1,0],['Maska','Nos'],20)]:
            for target in tar:
                rows=[]
                for t in np.r_[np.linspace(0,2,9),np.linspace(3,travel,16)]:
                    from pysk import R
                    axis=(R@direction) if tag=='I6' else direction
                    q=m[name].translate(np.asarray(axis)*t)
                    rows.append([round(t,3),round(collision(q,m[target]),6)])
                d['wsuw '+name+' / '+target]=rows
        for name in ('Cam','ToF'):
            B,P,_=eye_coordinate(name);field=transform(local_field(name),B,P)
            d['pole '+name]=round(collision(field,m['Maska']),6)
        print(tag,[(k,(max(v,key=lambda r:r[1]) if isinstance(v,list) else v))for k,v in d.items()],flush=True)
        checks[tag]=d
    added=(new['Potylica']-old['Potylica'])^box([-202,-92,151],[-106,92,242])
    gaps={}
    for name,obj in targets.items():
        fixed=name in ('Kolnierz_staly','H19_FrontFrame_Print','D24_FrontLowerShroud','D20_F0_Open_Adapter')
        vals=[]
        for a in ((-20,-10,0,10,20) if fixed else (0,)):
            for p in (-10,-7,-4,0,4,7,10):
                part=inv(obj,a,p);vol=collision(added,part)
                if vol>.00001:vals.append([a,p,round(vol,6)])
        gaps[name]=vals;print(name,vals[:4],flush=True)
    checks['nowy_material_tyl']=gaps
    (trial/'montaz.json').write_text(json.dumps(checks,indent=1))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
