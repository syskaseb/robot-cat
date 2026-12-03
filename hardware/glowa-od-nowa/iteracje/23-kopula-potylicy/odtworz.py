"""Recreate the posterior cap from the previously released complete Łuk model."""
from pathlib import Path
from importlib.util import find_spec
import argparse,hashlib,json,os,subprocess,sys

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('python_FreeCAD',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='pełny katalog hardware/glowa-od-nowa')
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    iterations=here.parent
    head=(args.zrodla or iterations.parent).resolve()
    prior=iterations/'22-poduszki-V1b-i-nasady'
    donor=prior/'Glowa-Oli-Luk.FCStd'
    with donor.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='27e431450cf132f93ddab2223aac794658615c310e46e5a5e0b32dbdd301913d'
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
    before,geo,after,prints=(root/n for n in ('Luk','geo','odczyt','wydruki'))
    doc=root/'Glowa-Oli-Kopula.FCStd'
    rb=head/'konstrukcja/readback.py'
    call(fc,rb,donor,before)
    call(sys.executable,here/'budowa/kopula_final.py',before,donor,geo)
    call(sys.executable,here/'budowa/wykonczenie.py',before,donor,geo)
    call(fc,here/'budowa/dokument.py',donor,geo,doc)
    call(fc,rb,doc,after)
    call(sys.executable,here/'budowa/eksport.py',prior,before,doc,after,geo,prints)
    expected=json.loads((here/'komplet.json').read_text('utf8'))
    result=json.loads((prints/'komplet.json').read_text('utf8'))
    assert expected['FCStd_SHA256']==result['FCStd_SHA256']
    for name,row in expected['wydruki'].items():
        assert result['wydruki'][name]['STL_SHA256']==row['STL_SHA256'],name
    print(result['FCStd_SHA256'],'STL 9/9')
if __name__=='__main__':main()
