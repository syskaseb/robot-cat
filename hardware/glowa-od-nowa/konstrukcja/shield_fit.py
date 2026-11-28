"""Targeted fixed and moving neck-cover checks; volumes are real intersections."""
from pathlib import Path
import json,sys,numpy as np
from mesh_core import readmesh,M
from stock_fit import intersects
from head_parts import transform
from neck_fit import joint
def run(src,folder,out):
    collar=readmesh(folder/'Kolnierz_staly.stl').simplify(.028)
    yaw=readmesh(folder/'Oslona_Yaw.stl').simplify(.028)
    oldc=readmesh(src/'Ola_Fore_Collar.npz');oldy=readmesh(src/'Ola_Neck_Sleeve.npz')
    newc=collar-oldc;newy=yaw-oldy
    touched=json.loads((folder/'grodz.json').read_text())['chronione']
    fixed={};turn={};rot={}
    for n in touched:
        try:m=readmesh(src/(n+'.npz')).simplify(.018)
        except ValueError:m=M.hull_points(np.load(src/(n+'.npz'))['v'])
        if n.startswith(('PITCH_HORN','PITCH_ORIGINAL','PITCH_FACTORY','PITCH_CROSS','PITCH_SHAFT','PITCH_INNER','PITCH_ROTATING')):rot[n]=m
        elif n.startswith(('PITCH_','Pitch688','D19D_Yaw','MG92B_Head_pitch','YAW_ROTATING','YAW_HORN','YAW_SHAFT','YAW_FACTORY')):turn[n]=m
        else:fixed[n]=m
    rows=[];clear=[]
    def record(label,a,b,y,p):
        if not intersects(a,b):return
        c=a^b
        if c.volume()>.02:rows.append([label,y,p,round(c.volume(),4),np.round(c.bounding_box(),2).tolist()])
    for n,m in fixed.items():record('dodatkowy material stalego / '+n,newc,m,0,0)
    for n,m in turn.items():record('dodatkowy material tulei / '+n,newy,m,0,0)
    for y in (-20,-10,0,10,20):
        R,t=joint(y,0);a=transform(yaw,R,t);b=transform(newy,R,t)
        record('cala tuleja / caly kolnierz',a,collar,y,0)
        clear.append([y,float(a.min_gap(collar,5.))])
        for n,m in fixed.items():record('nowa tuleja / '+n,b,m,y,0)
        for n,m in turn.items():record('staly / '+n,newc,transform(m,R,t),y,0)
        for p in (-10,0,10):
            r,v=joint(y,p)
            for n,m in rot.items():
                s=transform(m,r,v);record('staly / '+n,newc,s,y,p);record('tuleja / '+n,b,s,y,p)
    (out/'przeswity-oslon.json').write_text(json.dumps(dict(pozy_yaw_i_odstep_mm=clear,przenikanie_ponad_002_mm3=rows),indent=2),encoding='utf8')
    print('fixed/yaw gaps',clear,'stock interference',len(rows),rows[:3],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))


