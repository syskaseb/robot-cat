"""Build I9 from the adjacent pinned I8 assembly and verify the reopened result."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('praca','wynik','freecad-python'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    pkg=here.parents[1]
    core=pkg/'konstrukcja'
    i4=here.parent/'04-oczodol-poduszka'
    base_file=here.parent/'08-gotowosc-montazu/Glowa-Oli-I8.FCStd'
    work,out=args.praca.resolve(),args.wynik.resolve()
    if work==out or any(d==pkg or pkg in d.parents for d in (work,out)):
        raise ValueError('Podać dwa osobne katalogi poza repozytorium.')
    final=out/'Glowa-Oli-I9.FCStd'
    if final.exists():raise FileExistsError(final)
    for d in (work,out):d.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for k in ('TEMP','TMP','FREECAD_USER_HOME','MPLCONFIGDIR'):env[k]=str(work)
    env['PYTHONPATH']=os.pathsep.join([str(core),str(here.parent/'07-nasada-nosa'),str(here.parent/'06-profil'),str(i4),env.get('PYTHONPATH','')])
    env.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
    def run(exe,script,*a):
        subprocess.run([str(exe),'-B',str(script),*map(str,a)],env=env,cwd=work,check=True)
    py=sys.executable
    fc=args.freecad_python.resolve()
    base,new,world,oem=[work/s for s in ('i8','i9','powierzchnie','moduly')]
    run(fc,core/'readback.py',base_file,base)
    run(py,here/'stok.py',base,world)
    run(fc,here/'zapis.py',base_file,world,final)
    run(fc,core/'readback.py',final,new)
    matrices=out/'odczyt'
    matrices.mkdir(exist_ok=True)
    for n in ('Maska.npz','Nos.npz','odczyt.json'):shutil.copyfile(new/n,matrices/n)
    run(fc,here/'macierz.py',final,out/'macierz-osadzenia.json')
    run(py,core/'print_bed.py',matrices,out/'STL')
    run(fc,i4/'moduly_fc.py',final,oem)
    run(py,here/'montaz.py',base,new,oem,out)
    run(py,here/'sciany.py',base,new,out/'scianka.json')
    run(fc,core/'render_native.py',final,out/'widoki',pkg/'referencja')
    run(py,here/'pomiary.py',pkg,base,new,out)
    run(py,here/'plansze.py',pkg,base,new,out)
    run(py,here/'wkladka.py',pkg,base,new,out)
    run(py,here/'zgodnosc.py',base_file,final,base,new,world,out)
if __name__=='__main__':main()
