from pathlib import Path
import numpy as np,trimesh,hashlib,sys,json
from stol import check
def test(root,out):
    d=json.loads((root/'komplet.json').read_text('utf8'));items=d['wydruki'];assert len(items)==9
    table={}
    for name,p in items.items():
        path=(root/p['STL']).resolve()
        with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==p['STL_SHA256']
        m=trimesh.load_mesh(path,process=True);status=check(m.vertices,m.faces)
        table[name]=dict(**status,wymiary_na_stole_mm=m.extents.tolist(),z_rezerwa_16_16_8_mm=(m.extents+[16,16,8]).tolist(),trojkaty=len(m.faces),sha256=p['STL_SHA256'])
        assert status['zamknieta'] and status['orientacja'] and max(table[name]['z_rezerwa_16_16_8_mm'])<256
        print(name,status,flush=True)
    out.write_text(json.dumps(table,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':test(*map(Path,sys.argv[1:3]))
