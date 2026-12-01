"""Rebuild from the complete N cat; verify the two plate meshes after reopening."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("freecad_python",type=Path)
    parser.add_argument("scratch",type=Path)
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    core=here.parents[1]/'konstrukcja'
    src=here.parent/'15-uszy-40394'/'Glowa-Oli-N.FCStd'
    assert hashlib.sha256(src.read_bytes()).hexdigest()=='34e8673a61398f4a4cb62b0db4fb449067e2f38f0a2bfd0f7ce9104e0ea69fb4'
    work=args.scratch.resolve();work.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy();env['PYTHONPATH']=str(core);env['OPENBLAS_NUM_THREADS']='1'
    env['TEMP']=env['TMP']=str(work);env['VTK_SMP_MAX_THREADS']='2'
    def run(*cmd):subprocess.run(list(map(str,cmd)),check=True,env=env,cwd=work)
    py=sys.executable;fc=args.freecad_python.resolve()
    data=work/'siatki';sec=work/'sekcje';old=work/'N';native=work/'Glowa-Oli-C.FCStd'
    run(fc,core/'readback.py',src,old)
    run(py,here/'loft.py',old,sec)
    for name in ('Maska','Potylica'):run(py,here/'odgratowanie.py',sec,name)
    run(py,here/'zszycie.py',sec,data)
    run(py,here/'grafit.py',src,old,data)
    run(py,here/'odstep.py',data)
    run(py,here/'odchudzenie.py',data)
    run(fc,here/'zapis.py',src,data,native)
    read=work/'odczyt';run(fc,core/'readback.py',native,read)
    two=work/'do-druku';two.mkdir()
    for name in ('Maska','Potylica'):shutil.copyfile(read/(name+'.npz'),two/(name+'.npz'))
    run(py,core/'print_bed.py',two,work/'STL')
    for name in ('Maska','Potylica'):
        rel=Path('STL')/(name+'.stl')
        if hashlib.sha256((work/rel).read_bytes()).digest()!=hashlib.sha256((here/rel).read_bytes()).digest():
            raise ValueError(f'Różnica w STL {name}')
    run(fc,here/'widoki.py',core/'render_native.py',native,work/'widoki',core.parent/'referencja')
if __name__=='__main__':main()
