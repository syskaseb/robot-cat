from pathlib import Path
import numpy as np,json,sys
from mesh_core import readmesh
from rygiel import route
from montaz import translation
from stok import TO_WORLD
from osadzenie import R,T
def test(folder,out):
    # In the old insertion frame both the motion and the comparison of the
    # positive stop describe the same physical key.
    back=np.c_[R.T,-R.T@T]
    parts={n:readmesh(folder/(n+'.npz')).transform(back) for n in ('Maska','Nos','Rygiel_nosa','Oko_Cam','Oko_ToF')}
    result=route(parts);result['nosek_z_otwartym_ryglem']=translation(parts['Maska'],parts['Nos'],-TO_WORLD[:,0],62.)
    result['osadzenie_nosa_mm']=[(parts['Nos']^parts['Maska']).volume(),parts['Nos'].min_gap(parts['Maska'],2.)]
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)
if __name__=='__main__':test(*map(Path,sys.argv[1:3]))
