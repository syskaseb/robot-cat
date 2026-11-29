"""Rebuild from the accepted I3 in this checkout using the saved eye axes and I4 station table."""
import argparse,os,shutil,subprocess,sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('praca','wynik','freecad-python'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    here=Path(__file__).resolve().parent;pkg=here.parents[1];base=here.parent/'03-poduszki-broda'
    k=pkg/'konstrukcja';work=a.praca.resolve();out=a.wynik.resolve()
    if work==out or any(v==pkg or pkg in v.parents for v in (work,out)):
        raise ValueError('Wskaż oddzielne katalogi poza pakietem.')
    work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    model=out/'Glowa-Oli-I4.FCStd'
    if model.exists():raise FileExistsError(model)
    sys.path.insert(0,str(k));os.environ['PYTHONPATH']=str(k)+os.pathsep+os.environ.get('PYTHONPATH','')
    for n in ('TMP','TEMP','MPLCONFIGDIR','FREECAD_USER_HOME'):os.environ[n]=str(work)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
    def run(exe,script,*args):subprocess.run([str(exe),'-B',str(script),*map(str,args)],check=True)
    fc=a.freecad_python.resolve();source=base/'Glowa-Oli-I3.FCStd'
    run(fc,k/'readback.py',source,work/'i3')
    run(sys.executable,here/'panel.py',work/'i3',work)
    run(fc,here/'zapis.py',source,work,model)
    run(fc,k/'readback.py',model,work/'odczyt')
    from print_bed import run as bed
    changed=work/'zmienione';changed.mkdir(exist_ok=True)
    for n in ('Maska','Oko_Cam','Oko_ToF'):shutil.copyfile(work/'odczyt'/(n+'.npz'),changed/(n+'.npz'))
    bed(changed,out/'STL')
    run(sys.executable,here/'kontrola.py',work/'i3',work/'odczyt',out/'kontrola.json')
    run(sys.executable,here/'pas.py',model,work/'odczyt',out/'pas.json')
    run(fc,here/'moduly_fc.py',model,work/'moduly')
    run(sys.executable,here/'optyka.py',work/'moduly',work/'odczyt',out/'moduly.json')
    run(fc,here/'siatka_fc.py',source,model,out/'siatka.json')
    for name in ('przekroje','sciana'):
        run(sys.executable,here/(name+'.py'),work/'i3',work/'odczyt',out/(name+'.json'))
    run(fc,k/'render_native.py',model,out/'widoki',pkg/'referencja')
    run(sys.executable,here/'plansza.py',pkg,base/'widoki',out/'widoki',out/'Ola-I3-I4.png')
    run(sys.executable,here/'swiatlo.py',pkg/'referencja/oryginal-plansza.png',base/'widoki',out/'widoki',out/'swiatlo.json')
    sys.path.insert(0,str(base))
    from pomiar_cienia import compare
    import json
    rows=compare(base/'STL',out/'STL',base/'widoki',out/'widoki')
    chin=[{'u':r['u'],'Ola':r['Ola'],'I3':r['I2'],'I4':r['I3']} for r in rows]
    (out/'broda.json').write_text(json.dumps(chin,indent=2),encoding='utf8')
if __name__=='__main__':main()
