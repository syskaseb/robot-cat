"""Rebuild I10 starting at the I9 FCStd in the same checkout."""
import argparse,os,sys,subprocess,shutil
from pathlib import Path
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('praca','wynik','freecad-python'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();here=Path(__file__).resolve().parent;pkg=here.parents[1]
    work,out=args.praca.resolve(),args.wynik.resolve()
    if work==out or work in out.parents or out in work.parents or any(d==pkg or pkg in d.parents for d in (work,out)):
        raise ValueError('Użyj dwóch odrębnych katalogów poza pakietem źródłowym.')
    work.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    paths=[pkg/'konstrukcja',here.parent/'06-profil',here.parent/'02-uszy',here.parent/'04-oczodol-poduszka']
    env['PYTHONPATH']=os.pathsep.join([*map(str,paths),env.get('PYTHONPATH','')])
    env.update(TEMP=str(work),TMP=str(work),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1')
    def run(exe,script,*args):
        subprocess.run([str(exe),'-B',str(script),*map(str,args)],cwd=work,env=env,check=True)
    py=sys.executable;fc=args.freecad_python.resolve();core=paths[0];i6=paths[1]
    original=here.parent/'09-nosek-i-stoki/Glowa-Oli-I9.FCStd';native=out/'Glowa-Oli-I10.FCStd'
    base,new,shape,scene,colour,bed=[work/n for n in ('i9','i10','ksztalt','scena-i9','kolory','lozko')]
    run(fc,core/'readback.py',original,base)
    run(fc,core/'render_native.py',original,work/'widoki-i9',pkg/'referencja',scene)
    run(py,here/'granica.py',base,scene,out/'granica-v42.json')
    run(py,here/'sklepienie.py',base,shape)
    run(fc,here/'native.py',original,shape,native)
    run(fc,core/'readback.py',native,new)
    run(fc,here/'kolor_fc.py',native,colour)
    bed.mkdir(exist_ok=True)
    for name in ('Maska','Potylica'):shutil.copyfile(new/(name+'.npz'),bed/(name+'.npz'))
    run(py,core/'print_bed.py',bed,out/'STL')
    run(py,i6/'wydruki.py',out/'STL',out/'druk.json')
    run(py,here/'odbior.py',original,native,base,new,shape,out)
    run(py,here/'przymiarka.py',base,new,scene,out/'ruch.json')
    run(py,here/'rzuty.py',pkg,base,new,out)
    run(py,here/'duzy_skos.py',pkg,base,new,out)
    run(py,here/'widocznosc.py',pkg,scene,out,colour)
    run(py,here/'plansze.py',pkg,out)
    run(py,here/'nasady_i_kolor.py',pkg,base,new,out)
    run(py,i6/'tasmy.py',base,new,work/'tasma.json')
    import json
    data=json.loads((work/'tasma.json').read_text())
    for row in data:row['I9']=row.pop('I5');row['I10']=row.pop('I6')
    (out/'tasma.json').write_text(json.dumps(data,indent=1),encoding='utf8')
    shutil.copyfile(shape/'prowadnice.json',out/'prowadnice.json');shutil.copyfile(new/'odczyt.json',out/'odczyt.json')
if __name__=='__main__':main()
