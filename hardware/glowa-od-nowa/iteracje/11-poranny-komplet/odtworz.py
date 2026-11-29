"""Rebuild and check I11 using the two pinned native assemblies in this checkout."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('praca','wynik','freecad-python'):p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    here=Path(__file__).resolve().parent
    iterations=here.parent;pkg=here.parents[1];core=pkg/'konstrukcja'
    i9=iterations/'09-nosek-i-stoki';i10=iterations/'10-sklepienie'
    a=i9/'Glowa-Oli-I9.FCStd';b=i10/'Glowa-Oli-I10.FCStd'
    if hashlib.sha256(a.read_bytes()).hexdigest()!='17e870927da7d7baa4dffedb9b5b0439a5b0c84eefe30c53263ccc002b7533e6':raise ValueError('Źródło I9')
    work=args.praca.resolve();out=args.wynik.resolve();fc=args.freecad_python.resolve()
    if work==out or any(pkg==d or pkg in d.parents for d in (work,out)):raise ValueError('Użyj odrębnych katalogów poza pakietem.')
    for d in (work,out):d.mkdir(exist_ok=True,parents=True)
    env=os.environ.copy()
    paths=[here,core,i9,i10,iterations/'06-profil',iterations/'07-nasada-nosa',iterations/'02-uszy',iterations/'04-oczodol-poduszka',iterations/'03-poduszki-broda']
    env.update(PYTHONPATH=os.pathsep.join(map(str,paths)),TEMP=str(work),TMP=str(work),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',VTK_SMP_MAX_THREADS='2')
    def run(exe,script,*args):
        subprocess.run([str(exe),'-B',str(script),*map(str,args)],check=True,cwd=work,env=env)
    old9=work/'odczyt-i9';old10=work/'odczyt-i10';new=work/'odczyt-i11';mask=work/'powierzchnia'
    native=out/'Glowa-Oli-I11.FCStd';py=sys.executable
    run(fc,core/'readback.py',a,old9);run(fc,core/'readback.py',b,old10)
    run(py,here/'poduszki.py',old9,mask);run(fc,here/'zapis.py',b,mask,work/'przed.FCStd')
    run(fc,core/'readback.py',work/'przed.FCStd',work/'przed')
    run(py,here/'odtworz_kolnierz.py',work/'przed',work/'laty',here/'laty-kolnierza.npz')
    run(fc,here/'zapis_lokalny.py',work/'przed.FCStd',work/'laty',native)
    run(fc,core/'readback.py',native,new);run(py,core/'print_bed.py',new,out/'STL')
    run(fc,core/'render_native.py',native,out/'widoki',pkg/'referencja')
    run(py,here/'pomiary.py',pkg,old9,new,out/'widoki',i9/'widoki',out/'pomiary.json')
    run(py,here/'odbior11.py',a,b,old9,old10,new,out)
    run(fc,iterations/'04-oczodol-poduszka/moduly_fc.py',native,work/'moduly')
    run(py,iterations/'04-oczodol-poduszka/optyka.py',work/'moduly',new,out/'moduly.json')
    run(py,here/'wsuw.py',new,out/'wsuw.json')
    run(py,here/'plansza11.py',pkg,i9/'widoki',out)
    run(py,here/'poduszki.py',old9,work/'powtorzona-maska')
    run(py,here/'zgodnosc_plikow.py',pkg,i9,out,mask,work/'powtorzona-maska',new)
    shutil.copyfile(new/'odczyt.json',out/'odczyt.json')
if __name__=='__main__':main()
