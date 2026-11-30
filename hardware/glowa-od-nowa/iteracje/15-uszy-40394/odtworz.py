"""Build the selected assembly and re-export its two changed parts in a new scratch directory."""
import argparse,hashlib,os,shutil,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
base=here.parent/'14-pyszczek-i-tyl-uszu'
core=root/'konstrukcja'
def go(args,env):
    subprocess.run([str(a) for a in args],env=env,check=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('freecad_python',type=Path)
    p.add_argument('scratch',type=Path)
    a=p.parse_args();out=a.scratch.resolve();out.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy();env['PYTHONPATH']=os.pathsep.join([str(base),str(core),env.get('PYTHONPATH','')])
    py=sys.executable;fc=a.freecad_python;native=out/'Glowa-Oli-N.FCStd'
    f=base/'Glowa-Oli-I14-I15.FCStd';orig=here.parent/'13-brzeg-muszli/Glowa-Oli-I13.FCStd'
    go([fc,core/'readback.py',orig,out/'I13'],env)
    go([fc,core/'readback.py',f,out/'F'],env)
    go([py,here/'alternatywa.py',out/'I13',out/'forma',out/'F',here/'duze-uszy.json'],env)
    go([py,here/'oczysc_i.py',out/'forma',out/'scalone'],env)
    go([py,here/'wachlarz.py',out/'scalone',out/'geometria'],env)
    go([fc,here/'zapis_kolory.py',f,out/'geometria',native],env)
    go([fc,core/'readback.py',native,out/'odczyt'],env)
    two=out/'do-druku';two.mkdir()
    for name in ('Maska','Potylica'):
        shutil.copyfile(out/'odczyt'/(name+'.npz'),two/(name+'.npz'))
    go([py,core/'print_bed.py',two,out/'STL'],env)
    for name in ('Maska.stl','Potylica.stl'):
        expect=hashlib.sha256((here/'STL'/name).read_bytes()).digest()
        if hashlib.sha256((out/'STL'/name).read_bytes()).digest()!=expect:raise ValueError(name)
    go([fc,here/'widoki_native.py',core/'render_native.py',native,out/'widoki',root/'referencja'],env)
if __name__=='__main__':main()
