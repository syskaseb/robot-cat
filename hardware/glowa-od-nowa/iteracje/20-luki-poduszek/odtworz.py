"""Odtwarza maskę z bazowej geometrii i wymienia ją w złożeniu J."""
from pathlib import Path
from importlib.util import find_spec
import argparse
import hashlib
import json
import os
import subprocess
import sys

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('python_FreeCAD',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='pełny katalog hardware/glowa-od-nowa')
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    iterations=here.parent
    previous=iterations/'19-skron-i-potylica'
    legacy=iterations/'18-platek-noska'/'Glowa-Oli-V1b.FCStd'
    head=(args.zrodla or iterations.parent).resolve()
    core=head/'konstrukcja'
    meshlib=find_spec('meshlib')
    if meshlib is None:raise ImportError('MeshLib required in modelling Python')
    work=args.scratch.resolve()
    work.mkdir(parents=True,exist_ok=False)
    deps=[here/'budowa',previous/'budowa',iterations/'17-pyszczek-uszy-i-rowki'/'budowa',core,
          head/'iteracje/09-nosek-i-stoki',head/'iteracje/06-profil',head/'iteracje/07-nasada-nosa']
    deps.extend(Path(p).parent for p in meshlib.submodule_search_locations)
    env=os.environ.copy()
    env.update(PYTHONPATH=os.pathsep.join(map(str,deps)),TEMP=str(work),TMP=str(work),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    def call(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=work,env=env)
    fc=args.python_FreeCAD.resolve()
    j=previous/'Glowa-Oli-J.FCStd'
    base=work/'baza';old=work/'J-odczyt';geo=work/'siatki';geo.mkdir()
    with legacy.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='d195de479626659af7478cb31b410e37a5fc79c65ddf5ecf3e35bc233e33f830'
    call(fc,core/'readback.py',legacy,base)
    call(fc,core/'readback.py',j,old)
    call(sys.executable,here/'budowa/buduj.py',base,geo,legacy)
    native=work/'Glowa-Oli.FCStd'
    call(fc,here/'budowa/zapis_maski.py',j,geo,native)
    read=work/'odczyt';call(fc,core/'readback.py',native,read)
    dest=work/'wydanie'
    call(sys.executable,here/'budowa/wydaj_maske.py',previous,old,native,read,geo,dest)
    expected=json.loads((here/'komplet.json').read_text('utf8'))['wydruki']
    actual=json.loads((dest/'komplet.json').read_text('utf8'))['wydruki']
    for name in expected:assert actual[name]['STL_SHA256']==expected[name]['STL_SHA256'],name
    print(native,flush=True)
if __name__=='__main__':main()
