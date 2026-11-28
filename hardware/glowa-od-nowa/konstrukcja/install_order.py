"""Compare the real fixed cover and the original cover along a removal stroke.
This is a fitting aid for the assembly sequence before mounting the moving head."""
from pathlib import Path
import json,sys
from mesh_core import readmesh
from stock_fit import collision
def run(src,parts,out):
    guard=readmesh(parts/'Kolnierz_staly.stl').simplify(.055)
    stock={n:readmesh(src/(n+'.npz')).simplify(.04) for n in ('H19_FrontFrame_Print','D24_FrontLowerShroud','MG92B_Head_yaw','D22_CSI_ParkingClip','Pi4B_actual_PCB')}
    result={}
    for name,d in [('gora',(0,0,1)),('przod',(-1,0,0)),('gora_przod',(-.5,0,.866))]:
        rows=[]
        for t in (0,2,5,10,20,40,70,110,155):
            s=guard.translate([x*t for x in d])
            rows.append([t,{n:round(v,3) for n,m in stock.items() if (v:=collision(s,m))>.03}])
        result[name]=rows
    (out/'kolejnosc-kolnierza.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print({k:[(t,list(v)) for t,v in row if v][:3] for k,row in result.items()},flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))


