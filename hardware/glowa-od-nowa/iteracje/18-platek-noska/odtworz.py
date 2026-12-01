"""Rebuild the selected nose and socket from the committed whole-cat U3."""
import argparse,hashlib,importlib.util,json,os,subprocess,sys
from pathlib import Path
def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('freecad_python',type=Path);p.add_argument('scratch',type=Path)
    p.add_argument('--zrodla',type=Path,help='pełny hardware/glowa-od-nowa z brakującymi starszymi źródłami')
    p.add_argument('--same-siatki',action='store_true',help='zakończ po odtworzeniu dwóch siatek w położeniu złożonym')
    args=p.parse_args();here=Path(__file__).resolve().parent;head=here.parents[1];lib=args.zrodla or head
    donor=head/'iteracje/17-pyszczek-uszy-i-rowki';base=donor/'Glowa-Oli-U3.FCStd'
    core=head/'konstrukcja';bud=here/'budowa';old=donor/'budowa';it=lib/'iteracje'
    meta=json.loads((here/'komplet.json').read_text('utf8'))
    with base.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['U3_SHA256']
    scratch=args.scratch.resolve();scratch.mkdir(parents=True,exist_ok=False)
    read=scratch/'U3';geo=scratch/'siatki';geo.mkdir();fc=args.freecad_python.resolve()
    deps=[bud,old,it/'09-nosek-i-stoki',it/'07-nasada-nosa',it/'06-profil',core]
    spec=importlib.util.find_spec('meshlib')
    if spec is None:raise ImportError('Potrzebny jest MeshLib dla Pythona konstrukcji.')
    deps.extend(Path(path).parent for path in spec.submodule_search_locations)
    env=os.environ.copy();env.update(TEMP=str(scratch),TMP=str(scratch),PYTHONPATH=os.pathsep.join(map(str,deps)),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',VTK_SMP_MAX_THREADS='2')
    def call(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=scratch,env=env)
    def step(name,*items):call(sys.executable,bud/(name+'.py'),*items)
    call(fc,core/'readback.py',base,read)
    nose=geo/'Nos.npz';mask=geo/'Maska.npz'
    step('czolo_nosa',read/'Nos.npz',nose)
    step('dolny_powrot',read,nose,scratch/'powrot.npz')
    step('polaczenie_pod_nosem',scratch/'powrot.npz',nose,scratch/'gniazdo.npz')
    step('pod_platkiem',scratch/'gniazdo.npz',nose,mask)
    if args.same_siatki:return
    native=scratch/'Glowa-Oli-V1b.FCStd'
    call(fc,bud/'zapis_V1.py',base,geo,native)
    rd=scratch/'odczyt';call(fc,core/'readback.py',native,rd)
    step('wydruki_V1',base,read,native,rd,geo,scratch/'wydanie')
    actual=json.loads((scratch/'wydanie/komplet.json').read_text('utf8'))
    for name in meta['wydruki']:
        assert actual['wydruki'][name]['STL_SHA256']==meta['wydruki'][name]['STL_SHA256'],name
    call(fc,head/'iteracje/16-kopula-i-muszle/widoki.py',core/'render_native.py',native,scratch/'widoki',head/'referencja')
    print(native,actual['FCStd_SHA256'],flush=True)
if __name__=='__main__':run()
