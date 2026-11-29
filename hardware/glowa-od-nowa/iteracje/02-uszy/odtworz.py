"""Build I2 from the release checkout. Use system Python for the field and FreeCAD Python for the archive."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def rail_data():
    from nowe_uszy import drawing
    data={}
    for name,edges in zip(('ucho_zewnetrzne','ucho_wewnetrzne','ucho_polglebokosc'),drawing()):
        items=[]
        for e in edges:
            points=e.points(3) if e.kind=='arc' else e.ends()
            item={'rodzaj':e.kind,'punkty':[p.tolist() for p in points]}
            if e.kind=='arc':
                c,(r,a),(b,_)=e.p
                item.update(srodek_mm=c.tolist(),R_mm=r,katy_stopnie=[a,b])
            items.append(item)
        data[name]=items
    return data


def graft(base_read, new_parts, dest):
    from mesh_core import box,readmesh,export
    region=box([-236.,-110.,205.5],[-78.,110.,337.])
    for name in ('Maska','Potylica'):
        old=readmesh(base_read/(name+'.npz'))
        new=readmesh(new_parts/(name+'.stl'))
        export((old-region)+(new^region),dest/(name+'.stl'))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--praca',type=Path,required=True)
    p.add_argument('--wynik',type=Path,required=True)
    p.add_argument('--freecad-python',type=Path,required=True)
    a=p.parse_args()
    here=Path(__file__).resolve().parent
    package=here.parents[1]
    tools=package/'konstrukcja'
    work=a.praca.resolve()
    out=a.wynik.resolve()
    if (package in work.parents or package in out.parents or out==package or work==package
        or (out/'Glowa-Oli-I2.FCStd').exists()):
        raise ValueError('Użyj nowych katalogów poza pakietem.')
    work.mkdir(parents=True,exist_ok=True)
    out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(tools))
    for key in ('TEMP','TMP','FREECAD_USER_HOME','MPLCONFIGDIR'):
        os.environ[key]=str(work)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',VTK_SMP_MAX_THREADS='2',OPENBLAS_NUM_THREADS='1')
    def fc(script,*args):
        subprocess.run([str(a.freecad_python.resolve()),'-B',str(script),*map(str,args)],check=True)
    import form,head_parts,joint_space,neck_install,print_bed
    from nowe_uszy import ear_field
    baseline=here.parent/'01-dol-glowy/Glowa-Oli-I1.FCStd'
    stock=package.parent/'print-package-2026-11-25/ola-head-portrait/ocena-wygladu-V45/V45-profil.FCStd'
    fc(tools/'readback.py',baseline,work/'i1')
    fc(tools/'extract_inputs.py',stock,work/'native')
    joint_space.run(work/'native',work/'miejsce')
    form.ear=ear_field
    form.run(package/'referencja/wymiary-glowy.json',work/'bryla',.85)
    head_parts.generate(work/'bryla',work/'twarz')
    neck_install.run(work/'bryla',work/'twarz',work/'native',work/'miejsce',work/'czesci')
    graft(work/'i1',work/'czesci',work)
    rails=out/'prowadnice.json'
    rails.write_text(json.dumps(rail_data(),indent=2),encoding='utf8')
    model=out/'Glowa-Oli-I2.FCStd'
    fc(here/'natywny.py',baseline,work,rails,model)
    fc(tools/'readback.py',model,work/'odczyt')
    changed=work/'zmienione'
    changed.mkdir(exist_ok=True)
    for n in ('Maska','Potylica'):
        shutil.copyfile(work/'odczyt'/(n+'.npz'),changed/(n+'.npz'))
    print_bed.run(changed,out/'STL')
    fc(tools/'render_native.py',model,out/'widoki',package/'referencja')


if __name__=='__main__':
    main()
