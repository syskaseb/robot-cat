from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(new,baseline,package):
    orient=json.loads((package/'STL/orientacje.json').read_text(encoding='utf8'))
    files={}
    for p in sorted(new.glob('*.npz')):
        m=np.load(p);n=p.stem
        stl=(package if n=='Maska' else baseline)/'STL'/(n+'.stl')
        files[n]={'NPZ_SHA256':sha(p),'SHA256_wierzcholki_float32':hashlib.sha256(m['v'].astype('<f4').tobytes()).hexdigest(),'SHA256_sciany_int32':hashlib.sha256(m['f'].astype('<i4').tobytes()).hexdigest(),'STL_SHA256':sha(stl),'STL':('STL/' if n=='Maska' else '../11-poranny-komplet/STL/')+stl.name}
    assert len(files)==9
    native=package/'Glowa-Oli-I12.FCStd'
    info={'FCStd':native.name,'SHA256':sha(native),'zrodlo_I11_SHA256':sha(baseline/'Glowa-Oli-I11.FCStd'),'osiem_czesci_z_I11':True,'macierz_maski':orient['Maska'],'czesci':files}
    (package/'pliki.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
