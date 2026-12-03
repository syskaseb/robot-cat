"""Odtwarza policzki P w całym zapisanym kocie N."""
from importlib.util import find_spec
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('python_FreeCAD',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='pełny katalog hardware/glowa-od-nowa')
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    core=(args.zrodla or here.parent.parent).resolve()/'konstrukcja'
    base=here.parent/'20-luki-poduszek'
    previous=base/'Glowa-Oli-N.FCStd'
    with previous.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='ba91fee03a91a66cbbfd7ec07ffe00656f35d6e638c26d5c03caa8fee1edb83f'
    root=args.scratch.resolve();root.mkdir(parents=True,exist_ok=False)
    read_n=root/'baza';geo=root/'siatki';geo.mkdir()
    new=root/'Glowa-Oli.FCStd';read=root/'odczyt';dest=root/'wydanie'
    meshlib=find_spec('meshlib')
    if meshlib is None:raise ImportError('MeshLib required in modelling Python')
    deps=[here/'budowa',base/'budowa',here.parent/'19-skron-i-potylica'/'budowa',
          here.parent/'17-pyszczek-uszy-i-rowki'/'budowa',core]
    deps.extend(Path(p).parent for p in meshlib.submodule_search_locations)
    env=os.environ.copy()
    env.update(PYTHONPATH=os.pathsep.join(map(str,deps)),TEMP=str(root),TMP=str(root),
               OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    def call(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=root,env=env)
    fc=args.python_FreeCAD.resolve()
    call(fc,core/'readback.py',previous,read_n)
    call(sys.executable,here/'budowa/profil_plata.py',read_n,geo,previous)
    call(fc,base/'budowa/zapis_maski.py',previous,geo,new)
    call(fc,core/'readback.py',new,read)
    call(sys.executable,here/'budowa/wydaj_powrot.py',base,read_n,new,read,geo,dest)
    expected=json.loads((here/'komplet.json').read_text('utf8'))['wydruki']
    actual=json.loads((dest/'komplet.json').read_text('utf8'))['wydruki']
    for name in expected:assert actual[name]['STL_SHA256']==expected[name]['STL_SHA256'],name
    print(new,flush=True)
if __name__=='__main__':main()
