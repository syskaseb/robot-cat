from pathlib import Path
import json,sys
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
import trimesh,numpy as np
def run(folder,report):
    data={}
    for name in ('Maska','Potylica'):
        mesh=trimesh.load_mesh(folder/(name+'.stl'),process=True)
        shape=mn.meshFromFacesVerts(mesh.faces.astype('i'),mesh.vertices.astype('f'))
        pairs=mr.findSelfCollidingTriangles(shape)
        info=json.loads((folder/'orientacje.json').read_text())[name];aff=np.array(info['macierz_na_stol'])
        data[name]={'zamknieta':mesh.is_watertight,'spojna_orientacja':mesh.is_winding_consistent,'skladowe':mesh.body_count,'wszystkie_pary':len(pairs),'srodki_wskazan_w_ukladzie_glowy_mm':[np.round((mesh.triangles[int(p.aFace)].mean(0)-aff[:,3])@aff[:,:3],4).tolist() for p in pairs]}
    report.write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
