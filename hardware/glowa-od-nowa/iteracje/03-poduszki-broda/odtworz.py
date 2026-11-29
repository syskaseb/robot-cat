"""Build I3 from the released I2 and the shared p.6 source drawing."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path


def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--praca',type=Path,required=True)
    ap.add_argument('--wynik',type=Path,required=True)
    ap.add_argument('--freecad-python',type=Path,required=True)
    a=ap.parse_args()
    here=Path(__file__).resolve().parent;pkg=here.parents[1]
    work=a.praca.resolve();out=a.wynik.resolve()
    if any(p==pkg or pkg in p.parents for p in (work,out)) or (out/'Glowa-Oli-I3.FCStd').exists():
        raise ValueError('Podaj nowy katalog poza pakietem.')
    for p in (work,out):p.mkdir(exist_ok=True,parents=True)
    for k in ('TMP','TEMP','FREECAD_USER_HOME','MPLCONFIGDIR'):os.environ[k]=str(work)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
    k=pkg/'konstrukcja'
    sys.path[:0]=[str(k),str(here.parent/'01-dol-glowy')]
    from odtworz_dol import coordinates
    from model import build
    from print_bed import run as bed
    fc=lambda script,*args:subprocess.run([str(a.freecad_python.resolve()),'-B',str(script),*map(str,args)],check=True)
    i2=here.parent/'02-uszy/Glowa-Oli-I2.FCStd'
    ref=pkg/'referencja';model=out/'Glowa-Oli-I3.FCStd'
    fc(k/'readback.py',i2,work/'i2')
    build(json.loads((ref/'wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty'],work/'i2/Maska.npz',work,coordinates)
    fc(here/'zapis.py',i2,work/'Maska.stl',model)
    fc(k/'readback.py',model,work/'odczyt')
    changed=work/'zmienione';changed.mkdir(exist_ok=True)
    shutil.copyfile(work/'odczyt/Maska.npz',changed/'Maska.npz')
    bed(changed,out/'STL')
    fc(k/'render_native.py',model,out/'widoki',ref)


if __name__=='__main__':run()
