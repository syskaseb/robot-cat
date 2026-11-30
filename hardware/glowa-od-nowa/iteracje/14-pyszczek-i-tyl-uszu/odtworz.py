"""Recreate the complete native cat and the two changed printable parts from this checkout."""
import argparse,shutil,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
core=here.parents[1]/'konstrukcja'
def run(args):
    subprocess.run([str(a) for a in args],check=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('freecad_python',type=Path)
    parser.add_argument('scratch',type=Path)
    a=parser.parse_args()
    out=a.scratch.resolve();out.mkdir(parents=True,exist_ok=True)
    donor=here.parent/'13-brzeg-muszli/Glowa-Oli-I13.FCStd'
    native=out/'Glowa-Oli-I14-I15.FCStd'
    run([a.freecad_python,core/'readback.py',donor,out/'I13'])
    run([sys.executable,here/'geometria.py',out/'I13',out/'wejscie'])
    run([a.freecad_python,here/'zapis_fc.py',donor,out/'wejscie',native])
    run([a.freecad_python,core/'readback.py',native,out/'odczyt'])
    two=out/'wybrane';two.mkdir(exist_ok=True)
    for name in ('Maska','Potylica'):
        shutil.copyfile(out/'odczyt'/(name+'.npz'),two/(name+'.npz'))
    run([sys.executable,core/'print_bed.py',two,out/'STL'])
    run([a.freecad_python,core/'render_native.py',native,out/'widoki',here.parents[1]/'referencja'])
    run([sys.executable,here/'pomiar_profilu.py',out/'odczyt','I14-I15',out/'katy.json'])
    run([sys.executable,here/'uszy_pomiar.py',out/'odczyt',out/'uszy.json'])
if __name__=='__main__':main()
