"""Build I6 from the committed I5 document in two fresh external folders."""
import argparse,json,os,shutil,sys,subprocess
from pathlib import Path
def main():
    args=argparse.ArgumentParser(description=__doc__)
    for key in ('praca','wynik','freecad-python'):args.add_argument('--'+key,required=True,type=Path)
    args.add_argument('--montaz',action='store_true')
    args.add_argument('--obwiednie',type=Path,help='Katalog odtworzenia bazowego zawierający miejsce i ruch.')
    a=args.parse_args();here=Path(__file__).resolve().parent;pkg=here.parents[1];core=pkg/'konstrukcja'
    prev=here.parent/'05-potylica-zakladka';original=prev/'Glowa-Oli-I5.FCStd'
    work=a.praca.resolve();out=a.wynik.resolve();fc=a.freecad_python.resolve();py=sys.executable
    if work==out or any(p==pkg or pkg in p.parents for p in (work,out)):raise ValueError('Dwa oddzielne katalogi poza pakietem.')
    model=out/'Glowa-Oli-I6.FCStd'
    if model.exists():raise FileExistsError(model)
    for folder in (work,out):folder.mkdir(exist_ok=True,parents=True)
    for key in ('TEMP','TMP','FREECAD_USER_HOME','MPLCONFIGDIR'):os.environ[key]=str(work)
    os.environ['PYTHONPATH']=str(core)+os.pathsep+os.environ.get('PYTHONPATH','')
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',VTK_SMP_MAX_THREADS='2')
    def run(exe,path,*params):subprocess.run([str(exe),'-B',str(path),*map(str,params)],check=True)
    base=work/'i5';trial=work/'czesci';new=work/'odczyt';plate=work/'wydruki'
    run(fc,core/'readback.py',original,base)
    run(py,here/'model.py',base,trial)
    run(fc,here/'donor.py',trial/'Maska.npz',trial/'panel.FCStd')
    run(fc,here/'poza_fc.py',trial/'poza.FCStd')
    run(py,here/'native.py',original,base,trial,model)
    run(fc,core/'readback.py',model,new)
    read=json.loads((new/'odczyt.json').read_text(encoding='utf8'));read['pliki_dokumentow']=[model.name]
    (out/'odczyt.json').write_text(json.dumps(read,indent=2),encoding='utf8')
    shutil.copyfile(trial/'luki.json',out/'luki.json');plate.mkdir(exist_ok=True)
    for n in ('Maska','Potylica'):shutil.copyfile(new/(n+'.npz'),plate/(n+'.npz'))
    run(py,core/'print_bed.py',plate,out/'STL');run(py,here/'wydruki.py',out/'STL',out/'wydruki.json')
    run(fc,core/'render_native.py',model,out/'widoki',pkg/'referencja')
    run(py,here/'porownaj.py',pkg,base,new,out)
    run(py,here/'plansze.py',pkg,prev/'widoki',out)
    run(py,here/'przekroje.py',pkg,base,new,out)
    run(py,here/'kontrola.py',pkg,base,new,model,out/'kontrola.json')
    run(py,here/'sciana.py',base,new,out/'sciana.json')
    run(py,here/'tasmy.py',base,new,out/'tasma.json')
    if a.montaz:
        scene=work/'scena';sensors=work/'czujniki';i4=here.parent/'04-oczodol-poduszka'
        run(fc,core/'render_native.py',original,work/'widoki-i5',pkg/'referencja',scene)
        run(py,here/'zakres.py',base,new,scene,out/'zakres.json')
        run(py,here/'przymiarka.py',base,new,scene);shutil.copyfile(new/'montaz.json',out/'montaz.json')
        run(fc,i4/'moduly_fc.py',model,sensors);run(py,i4/'optyka.py',sensors,new,out/'moduly.json')
    if a.obwiednie:run(py,here/'kable.py',base,new,a.obwiednie.resolve(),out/'kable.json')
if __name__=='__main__':main()
