"""Rebuild the V1b-derived occiput, cheeks, optical carrier and cable passage."""
from pathlib import Path
from importlib.util import find_spec
import numpy as np,sys,json,hashlib,subprocess,argparse,os
def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('python_FreeCAD',type=Path);parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='pełny katalog hardware/glowa-od-nowa')
    args=parser.parse_args();here=Path(__file__).resolve().parent
    head=here.parents[1];lib=(args.zrodla or head).resolve();core=lib/'konstrukcja';bud=here/'budowa'
    src=here.parent/'18-platek-noska'/'Glowa-Oli-V1b.FCStd'
    with src.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='d195de479626659af7478cb31b410e37a5fc79c65ddf5ecf3e35bc233e33f830'
    work=args.scratch.resolve();work.mkdir(parents=True,exist_ok=False)
    read=work/'baza';dest=work/'siatki';dest.mkdir();pre=work/'przed-przelotem';pre.mkdir()
    deps=[bud,here.parent/'17-pyszczek-uszy-i-rowki'/'budowa',core,lib/'iteracje/09-nosek-i-stoki',lib/'iteracje/06-profil',lib/'iteracje/07-nasada-nosa']
    meshlib=find_spec('meshlib')
    if meshlib is None:raise ImportError('Install MeshLib in the modelling Python environment.')
    deps.extend(Path(p).parent for p in meshlib.submodule_search_locations)
    env=os.environ.copy();env.update(PYTHONPATH=os.pathsep.join(map(str,deps)),TEMP=str(work),TMP=str(work),OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    def call(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=work,env=env)
    fc=args.python_FreeCAD.resolve();call(fc,core/'readback.py',src,read)
    call(sys.executable,bud/'buduj.py',read,pre,dest,src)
    native=work/'Glowa-Oli.FCStd';call(fc,bud/'zloz.py',src,dest,native,11.5)
    new=work/'odczyt';call(fc,core/'readback.py',native,new)
    call(sys.executable,bud/'wydruki.py',src,read,native,new,dest,work/'wydanie')
    expect=json.loads((here/'komplet.json').read_text('utf8'))['wydruki']
    actual=json.loads((work/'wydanie/komplet.json').read_text('utf8'))['wydruki']
    for name in expect:assert expect[name]['STL_SHA256']==actual[name]['STL_SHA256'],name
    print(native,flush=True)
if __name__=='__main__':run()
