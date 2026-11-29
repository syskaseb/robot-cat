"""Check only added material at the front against neck motion and the two wiring corridors."""
from pathlib import Path
import json,sys
import manifold3d as mf
from mesh_core import readmesh,M
from stock_fit import collision
from zakres import sweep
def run(base,after,scene,out,routing=None):
    added=readmesh(after/'Maska.npz')-readmesh(base/'Maska.npz')
    def read(n):
        file=base/(n+'.npz')
        return readmesh(file if file.exists() else scene/(n+'.npz'))
    groups={'stale':['Kolnierz_staly','D20_F0_Open_Adapter','H19_FrontFrame_Print','D24_FrontLowerShroud'],
            'skret':['Oslona_Yaw','D19D_YawSaddle','MG92B_Head_pitch']}
    report={'przyrost_mm3':added.volume(),'grupy':groups}
    for group,names in groups.items():
        together=M.batch_boolean([read(n) for n in names],mf.OpType.Add)
        report[group]=sweep(added,together,20 if group=='stale' else 0,10)
    if routing:
        report['nowy_material_w_obwiedni_mm3']={n:collision(added,readmesh(routing/p)) for n,p in [('CSI','miejsce/csi-w-pitch.stl'),('ToF','ruch/tof-pitch.stl')]}
    out.write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
