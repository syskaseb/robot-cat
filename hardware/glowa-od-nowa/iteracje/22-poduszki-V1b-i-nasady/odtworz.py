"""Rebuild the V1b face on the P assembly and verify the two print exports."""
from pathlib import Path
from importlib.util import find_spec
import argparse,hashlib,json,os,subprocess,sys

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('python_FreeCAD',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='pełny katalog hardware/glowa-od-nowa')
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    iterations=here.parent
    head=(args.zrodla or iterations.parent).resolve()
    old=iterations/'18-platek-noska'/'Glowa-Oli-V1b.FCStd'
    prior=iterations/'21-powrot-policzka'
    p=prior/'Glowa-Oli-P.FCStd'
    assert sha(p)=='1b99064f7bc90d6a97ef545dfe233301b59cf5317d253171fb6487c490e32752'
    assert sha(old)=='d195de479626659af7478cb31b410e37a5fc79c65ddf5ecf3e35bc233e33f830'
    root=args.scratch.resolve()
    root.mkdir(exist_ok=False,parents=True)
    env=os.environ.copy()
    meshlib=find_spec('meshlib')
    if meshlib is None:raise ImportError('MeshLib required in modelling Python')
    deps=[here/'budowa',iterations/'19-skron-i-potylica'/'budowa',iterations/'17-pyszczek-uszy-i-rowki'/'budowa',head/'konstrukcja']
    deps.extend(Path(d).parent for d in meshlib.submodule_search_locations)
    env.update(PYTHONPATH=os.pathsep.join(map(str,deps)),TEMP=str(root),TMP=str(root),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    def call(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=root,env=env)
    fc=args.python_FreeCAD.resolve()
    base,prev,geo,read,dest=(root/n for n in ('V1b','P','geo','odczyt','wydanie'))
    doc=root/'Glowa-Oli-Luk.FCStd'
    rb=head/'konstrukcja/readback.py'
    call(fc,rb,old,base)
    call(fc,rb,p,prev)
    call(sys.executable,here/'budowa/buduj.py',base,prev,old,p,geo)
    call(fc,iterations/'17-pyszczek-uszy-i-rowki/budowa/dokument.py',p,geo,doc)
    call(fc,rb,doc,read)
    call(sys.executable,here/'budowa/eksport.py',prior,prev,doc,read,geo,dest)
    expected=json.loads((here/'komplet.json').read_text('utf8'))
    saved=json.loads((dest/'komplet.json').read_text('utf8'))
    for n,r in expected['wydruki'].items():
        assert saved['wydruki'][n]['STL_SHA256']==r['STL_SHA256'],n
    print('FCStd SHA256',sha(doc),'STL 9/9',flush=True)
if __name__=='__main__':main()
