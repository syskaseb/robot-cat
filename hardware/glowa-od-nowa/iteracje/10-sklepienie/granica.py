"""Move only a real section of the rear shell to gauge the source-row-42 deficit."""
from pathlib import Path
import sys,json,numpy as np
from mesh_core import readmesh,box
from neck_fit import inv
from stock_fit import collision
def run(base,scene,out):
    rear=readmesh(base/'Potylica.npz')
    names=('Kolnierz_staly','Oslona_Yaw','H19_FrontFrame_Print')
    obstacles={}
    for n in names:
        src=base/(n+'.npz')
        solid=readmesh(src if src.exists() else scene/src.name)
        for y in ([-20,0,20] if n!='Oslona_Yaw' else [0]):
            for p in (-10,0,10):obstacles[n,y,p]=inv(solid,y,p)
    rows=[]
    for side in (-1,1):
        y=side*58.6
        section=rear^box([-153,y-7.,180.],[-129.,y+7.,189.])
        r={'strona':side,'objetosc_wycinka_mm3':section.volume(),'przesuniecia':[]}
        for dx in [0.,4.,8.,12.,16.75]:
            moved=section.translate([dx,0,0]);tests=[]
            for (n,yaw,pitch),s in obstacles.items():
                vol=collision(moved,s)
                if vol>.0001:tests.append([n,yaw,pitch,round(vol,4)])
            r['przesuniecia'].append({'dX_mm':dx,'styki_mm3':tests})
        rows.append(r)
    out.write_text(json.dumps(rows,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
