"""Intersections with existing routed head-local harness envelopes."""
from pathlib import Path
import json,sys
from mesh_core import readmesh
from stock_fit import collision
def run(base,new,routing,out):
    result={}
    for key,file in [('CSI','miejsce/csi-w-pitch.stl'),('ToF','ruch/tof-pitch.stl')]:
        env=readmesh(routing/file)
        result[key]={tag:{n:round(collision(env,readmesh(folder/(n+'.npz'))),6) for n in ('Maska','Potylica','Nos','Rygiel_nosa')} for tag,folder in [('I5',base),('I6',new)]}
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
