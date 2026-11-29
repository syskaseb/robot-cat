"""Rebuild the cheek correction from the released I11 and produce evidence from the reopened assembly."""
import sys,os,tempfile,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
pkg=here.parents[1];core=pkg/'konstrukcja';it=here.parent
base=it/'11-poranny-komplet'
def main(fc,work):
    work.mkdir(exist_ok=False,parents=True)
    env=os.environ.copy()
    paths=[here,base,core]+[it/p for p in ['10-sklepienie','02-uszy','03-poduszki-broda','04-oczodol-poduszka','09-nosek-i-stoki','06-profil','07-nasada-nosa']]
    env['PYTHONPATH']=os.pathsep.join(map(str,paths))+os.pathsep+env.get('PYTHONPATH','')
    env.update(TMP=str(work),TEMP=str(work),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1')
    def run(exe,script,*args):
        subprocess.run([str(exe),'-B',str(script),*map(str,args)],env=env,cwd=work,check=True)
    original=base/'Glowa-Oli-I11.FCStd';native=work/'Glowa-Oli-I12.FCStd'
    old=work/'przed';new=work/'odczyt-I12';py=sys.executable;single=work/'maska-na-stol'
    run(fc,core/'readback.py',original,old)
    run(py,here/'wygladz.py',old/'Maska.npz',work/'nowa/Maska.npz')
    run(fc,here/'zapis12.py',original,work/'nowa',native)
    run(fc,core/'readback.py',native,new)
    single.mkdir()
    import shutil
    shutil.copyfile(new/'Maska.npz',single/'Maska.npz')
    run(py,core/'print_bed.py',single,work/'STL')
    run(py,here/'odbior12.py',original,native,old,new,work/'STL/Maska.stl',work/'odbior.json')
    run(py,here/'kontur.py',old,new,work/'kontur.json')
    run(fc,core/'render_native.py',native,work/'widoki',pkg/'referencja')
    run(py,here/'uszy.py',new,it/'02-uszy/porownanie.json',work/'uszy.json')
    run(py,here/'plansze.py',pkg,base/'widoki',work/'widoki',work)
    run(py,here/'plansza_uszu.py',pkg,work/'widoki',work/'uszy.json',work/'Ola-I12-uszy.png')
    run(py,here/'pakiet.py',new,base,work)
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:3]])
