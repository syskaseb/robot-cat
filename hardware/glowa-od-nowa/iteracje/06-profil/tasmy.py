"""Test the modeled ribbon itself where the padded routing reserve meets the shells."""
from pathlib import Path
import json,sys,numpy as np
from cable import sample,band
from neck_fit import inv
from mesh_core import readmesh
from stock_fit import collision
def run(base,new,out):
    shells={tag:{n:readmesh(folder/(n+'.npz')) for n in ('Maska','Potylica')} for tag,folder in [('I5',base),('I6',new)]}
    rows=[]
    for y in (-20,-10,0,10,20):
        for p in (-10,-5,0,5,10):
            x,w,n,_=sample(y,p);r=inv(band(x,w,n),y,p)
            rows.append({'yaw':y,'pitch':p,**{tag:{n:round(collision(r,m),6) for n,m in parts.items()} for tag,parts in shells.items()}})
    out.write_text(json.dumps(rows,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
