"""Regenerate the saved finish, nine geometry arrays, face colours and registered views."""
from pathlib import Path
import os,subprocess,sys
def run(freecad,work):
    here=Path(__file__).resolve().parent
    root=here.parents[1];core=root/'konstrukcja'
    base=here.parent/'12-plynne-policzki'
    original=base/'Glowa-Oli-I12.FCStd';native=work/'Glowa-Oli-I13.FCStd'
    work.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,TMP=str(work),TEMP=str(work),PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2')
    env['PYTHONPATH']=os.pathsep.join([str(core),str(here.parent/'02-uszy'),env.get('PYTHONPATH','')])
    def step(exe,script,*args):
        subprocess.run([str(exe),'-B',str(script),*map(str,args)],env=env,cwd=work,check=True)
    arrays=work/'odczyt-I13';finish=work/'barwy-I13';views=work/'widoki'
    finish.mkdir(exist_ok=True)
    step(freecad,core/'readback.py',original,work/'odczyt-I12')
    step(sys.executable,here/'powierzchnia13.py',original,work/'odczyt-I12',work/'podzial')
    step(freecad,here/'zapis13.py',original,work/'podzial',native,work/'zapis.json')
    step(freecad,core/'readback.py',native,arrays)
    step(sys.executable,here/'kontrola_siatki.py',base,work/'odczyt-I12',arrays,work/'podzial',work/'siatki.json')
    step(freecad,here/'odczyt_barwy.py',native,finish)
    step(freecad,core/'render_native.py',native,views,root/'referencja')
    step(sys.executable,here/'odbior13.py',base,arrays,finish,views,here/'kotwy-Zeno.json',work/'odbior.json')
    step(sys.executable,here/'plansza13.py',root/'referencja/oryginal-plansza.png',here/'kotwy-Zeno.json',base/'widoki',views,work/'Ola-I12-I13.png')
if __name__=='__main__':run(*[Path(v).resolve() for v in sys.argv[1:3]])
