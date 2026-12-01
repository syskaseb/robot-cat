"""Rebuild the four print meshes from the two versioned FreeCAD donors."""
from pathlib import Path
import argparse,os,sys,subprocess,hashlib,shutil,json
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('freecad_python',type=Path);parser.add_argument('scratch',type=Path)
    parser.add_argument('--zrodla',type=Path,help='hardware/glowa-od-nowa z pełnego checkoutu w tej samej wersji')
    args=parser.parse_args();here=Path(__file__).resolve().parent
    bud=here/'budowa';candidate=here/'Geometria.json';cfg=json.loads(candidate.read_text('utf8'))
    head=here.parents[1];lib=(args.zrodla or head).resolve();core=head/'konstrukcja';it=lib/'iteracje'
    donor=head/'iteracje/16-kopula-i-muszle';c=donor/'Glowa-Oli-C.FCStd';n=it/'15-uszy-40394/Glowa-Oli-N.FCStd'
    for mdl,key in [(c,'C'),(n,'N')]:
        with mdl.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=cfg['dawcy_SHA256'][key]:raise ValueError((mdl,actual))
    work=args.scratch.resolve();work.mkdir(parents=True,exist_ok=False)
    fc=args.freecad_python.resolve();py=sys.executable;env=os.environ.copy()
    env['TEMP']=env['TMP']=str(work);env['OPENBLAS_NUM_THREADS']='1';env['VTK_SMP_MAX_THREADS']='2';env['PYTHONDONTWRITEBYTECODE']='1'
    paths=[bud,donor,it/'09-nosek-i-stoki',it/'07-nasada-nosa',it/'06-profil',core]
    import importlib.util
    meshlib=importlib.util.find_spec('meshlib')
    if meshlib is None:raise ImportError('Do odtworzenia geometrii potrzebny jest MeshLib dla Pythona konstrukcji.')
    paths.extend(Path(p).parent for p in meshlib.submodule_search_locations)
    env['PYTHONPATH']=os.pathsep.join(map(str,paths))
    def run(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=work,env=env)
    def step(name,*items):run(py,bud/(name+'.py'),*items)
    cr=work/'C';nr=work/'N';sec=work/'sekcje'
    run(fc,core/'readback.py',c,cr);run(fc,core/'readback.py',n,nr)
    step('dol_do_odtworzenia',cr,c,work/'pyszczek')
    step(cfg['profil_ucha'],nr,sec);root=work/'powloki'/'siatki'
    step('gora_szycie',sec,cr,work/'pyszczek'/'dol',nr,n,root)
    cut=work/'linie'/'siatki';floor=work/'dno'/'siatki';seam=work/'wierzch'/'siatki'
    step('tory',root,here/'wzory.json',cut)
    pristine=cut.parent/'bez-rowkow.npz'
    step('dno',pristine,cut,floor);step('wezel',pristine,floor,seam)
    form=work/'gniazdo'/'siatki';step('gorny_brzeg',seam,form)
    final=work/'docelowe'/'siatki';step('wachlarze',form,final)
    model=work/'Glowa-Oli.FCStd';run(fc,bud/'dokument.py',c,final,model)
    read=work/'odczyt';run(fc,core/'readback.py',model,read)
    stl=work/'STL';step('stol',read,stl)
    index=work/'komplet.json';step('wydanie',c,cr,model,read,final,stl,index)
    actual=json.loads(index.read_text('utf8'));issued=json.loads((here/'komplet.json').read_text('utf8'))
    mismatches=[name for name,part in actual['wydruki'].items() if part['STL_SHA256']!=issued['wydruki'][name]['STL_SHA256']]
    if mismatches:raise ValueError(('Różne STL',mismatches))
    run(fc,donor/'widoki.py',core/'render_native.py',model,work/'widoki',head/'referencja')
    print(model,actual['FCStd_SHA256'],flush=True)
if __name__=='__main__':main()
