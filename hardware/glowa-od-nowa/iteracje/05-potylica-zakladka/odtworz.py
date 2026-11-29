"""Rebuild I5 from the checked-in I4. Models and intermediate meshes go to separate folders."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('praca','wynik','freecad-python'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--montaz',action='store_true',help='Odtwórz scenę I4, test zakresu, obie skrajne pozy i mapy części.')
    args=p.parse_args();here=Path(__file__).resolve().parent;pkg=here.parents[1];k=pkg/'konstrukcja'
    prev=here.parent/'04-oczodol-poduszka';original=prev/'Glowa-Oli-I4.FCStd'
    work=args.praca.resolve();out=args.wynik.resolve();fc=args.freecad_python.resolve()
    if work==out or any(d==pkg or pkg in d.parents for d in (work,out)):raise ValueError('Dwa oddzielne katalogi poza pakietem.')
    for d in (work,out):d.mkdir(parents=True,exist_ok=True)
    model=out/'Glowa-Oli-I5.FCStd'
    if model.exists():raise FileExistsError(model)
    for n in ('TMP','TEMP','MPLCONFIGDIR','FREECAD_USER_HOME'):os.environ[n]=str(work)
    os.environ['PYTHONPATH']=str(k)+os.pathsep+os.environ.get('PYTHONPATH','')
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1')
    def run(exe,script,*params):subprocess.run([str(exe),'-B',str(script),*map(str,params)],check=True)
    py=sys.executable;source=work/'i4';world=work/'dwie';after=work/'odczyt';changed=work/'stl-na-stol'
    run(fc,k/'readback.py',original,source);run(py,here/'zakladka.py',source,world);run(fc,here/'zapis.py',original,world,model)
    run(fc,k/'readback.py',model,after);changed.mkdir(exist_ok=True)
    summary=json.loads((after/'odczyt.json').read_text(encoding='utf8'))
    summary['pliki_dokumentow']=[model.name]
    (out/'odczyt.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    for n in ('Potylica','Oslona_Yaw'):shutil.copyfile(after/(n+'.npz'),changed/(n+'.npz'))
    run(py,k/'print_bed.py',changed,out/'STL')
    run(fc,here/'siatka_native.py',original,model,out/'STL',out/'siatka.json')
    run(py,here/'cztery.py',source,after,out/'cztery-rzedy.json')
    run(py,here/'sciany.py',source,world);shutil.copyfile(world/'sciana.json',out/'sciana.json')
    run(py,here/'korzen.py',source,out/'nasada.json')
    run(fc,k/'render_native.py',model,out/'widoki',pkg/'referencja')
    run(py,here/'plansza.py',pkg,prev/'widoki',out/'widoki',out/'cztery-rzedy.json',out/'Ola-I4-I5.png')
    run(py,here/'broda.py',pkg,out/'widoki',out/'broda.json')
    run(py,k/'closing_metrics.py',world,out)
    if args.montaz:
        scene=work/'scena-i4'
        run(fc,k/'render_native.py',original,work/'widoki-i4',pkg/'referencja',scene)
        run(py,here/'przekroj.py',source,scene,out)
        run(py,here/'ruch.py',source,scene,world);run(py,here/'styk.py',source,scene,world)
        for n in ('ruch.json','styk.json'):shutil.copyfile(world/n,out/n)
        run(py,here/'widok.py',scene,source,source,work/'pozy-i4',pkg)
        run(py,here/'widok.py',scene,source,world,work/'pozy-i5',pkg)
        run(py,here/'widocznosc.py',work/'pozy-i4',work/'pozy-i5',out)
if __name__=='__main__':main()
