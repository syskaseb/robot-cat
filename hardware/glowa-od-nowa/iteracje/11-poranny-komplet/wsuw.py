"""Recheck the retained insertion paths against the final cheek backing."""
from pathlib import Path
import json,sys
from mesh_core import readmesh
from rygiel import route
from montaz import translation
from stok import TO_WORLD
def run(folder,out):
    parts={n:readmesh(folder/(n+'.npz')) for n in ('Nos','Maska','Rygiel_nosa','Oko_Cam','Oko_ToF')}
    data=route(parts)
    data['nosek_z_otwartym_ryglem']=translation(parts['Maska'],parts['Nos'],-TO_WORLD[:,0],62.)
    out.write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
