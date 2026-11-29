"""Regenerate the selected I7 shell, installed robot, views and local checks from I6."""
from pathlib import Path
import argparse,shutil,subprocess,sys,os
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('praca','wynik','freecad-python'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--obwiednie',type=Path,help='Katalog bazowego odtworzenia z podkatalogami miejsce i ruch.')
    a=p.parse_args();here=Path(__file__).resolve().parent;pkg=here.parents[1]
    prev=here.parent/'06-profil';i4=here.parent/'04-oczodol-poduszka';core=pkg/'konstrukcja'
    original=prev/'Glowa-Oli-I6.FCStd';work=a.praca.resolve();out=a.wynik.resolve();fc=a.freecad_python.resolve()
    if work==out or any(d==pkg or pkg in d.parents for d in (work,out)):raise ValueError('Dwa osobne katalogi poza repozytorium.')
    model=out/'Glowa-Oli-I7.FCStd'
    if model.exists():raise FileExistsError(model)
    for d in (work,out):d.mkdir(exist_ok=True,parents=True)
    for n in ('TEMP','TMP','MPLCONFIGDIR','FREECAD_USER_HOME'):os.environ[n]=str(work)
    os.environ['PYTHONPATH']=os.pathsep.join([str(core),str(prev),str(i4),os.environ.get('PYTHONPATH','')])
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1')
    def run(exe,script,*args):subprocess.run([str(exe),'-B',str(script),*map(str,args)],check=True)
    base=work/'i6';new=work/'odczyt';trial=work/'grzbiet';scene=work/'scena';plate=work/'stol';oem=work/'moduly'
    py=sys.executable
    run(fc,core/'readback.py',original,base)
    run(py,here/'grzbiet.py',base/'Maska.npz',trial)
    run(py,here/'zapis.py',original,base,trial,model);shutil.copyfile(trial/'prowadnice.json',out/'prowadnice.json')
    run(fc,core/'readback.py',model,new)
    plate.mkdir(exist_ok=True);shutil.copyfile(new/'Maska.npz',plate/'Maska.npz')
    run(py,core/'print_bed.py',plate,out/'STL')
    run(fc,i4/'moduly_fc.py',model,oem)
    run(py,here/'kontrola.py',base,new,oem,out)
    run(fc,core/'render_native.py',model,out/'widoki',pkg/'referencja',scene)
    run(py,here/'rzuty.py',pkg,scene,out)
    run(py,here/'pomiar.py',pkg,base,new,out/'profil.json')
    run(py,here/'plansze.py',pkg,prev/'widoki',out)
    run(py,here/'sprawdzenie.py',prev,base,new,trial,out)
    run(py,here/'ruch.py',base,new,scene,out/'ruch.json',*([a.obwiednie.resolve()] if a.obwiednie else []))
if __name__=='__main__':main()
