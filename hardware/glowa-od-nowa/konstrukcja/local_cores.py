from pathlib import Path
import json,numpy as np,sys
from tof_route import tube
from mesh_core import readmesh

def check(src,data,out):
    q=json.loads(data.read_text(encoding='utf8'))
    clip=readmesh(src/'D22_CSI_ParkingClip.npz');rows=[]
    for pose in q['pozy']:
        for i,points in enumerate(pose['zyly']):
            if len(points)<2:continue
            m=tube(np.asarray(points,dtype=float),1.05,32)
            rows.append(dict(yaw=pose['yaw'],pitch=pose['pitch'],zyla=11+i,odstep_mm=float(m.min_gap(clip,12.)),przenikanie_mm3=float((m^clip).volume())))
    out.write_text(json.dumps(rows,indent=2),encoding='utf8')
    print('real jackets vs clip',min(r['odstep_mm'] for r in rows),max(r['przenikanie_mm3'] for r in rows))
if __name__=='__main__':check(*map(Path,sys.argv[1:4]))

