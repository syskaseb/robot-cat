"""Regenerate the head from the checked-out p.6 drawing and native stock."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--praca',required=True,type=Path)
    ap.add_argument('--wynik',required=True,type=Path)
    ap.add_argument('--freecad-python',required=True,type=Path)
    ap.add_argument('--etap',choices=('wszystko','ksztalt','montaz','zapis'),default='wszystko')
    a=ap.parse_args()
    k=Path(__file__).resolve().parent;package=k.parent;ref=package/'referencja'
    work=a.praca.resolve();out=a.wynik.resolve();fc=a.freecad_python.resolve()
    if out==package or package in out.parents or work==package or package in work.parents:
        raise ValueError('Wybierz oddzielne katalogi roboczy i wynikowy poza pakietem.')
    source=package.parent/'print-package-2026-11-25/ola-head-portrait/ocena-wygladu-V45/V45-profil.FCStd'
    if not source.is_file() or not fc.is_file():raise FileNotFoundError((source,fc))
    tmp=work/'tmp';tmp.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    for n in ('TEMP','TMP','XDG_CACHE_HOME','MPLCONFIGDIR','FREECAD_USER_HOME'):os.environ[n]=str(tmp)
    os.environ.update(PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1',VTK_SMP_MAX_THREADS='2')
    def run(n,*args,native=False):
        print(n,flush=True)
        subprocess.run([str(fc) if native else sys.executable,'-B',str(k/(n+'.py')),*map(str,args)],cwd=work,check=True)
    src=tmp/'native';form=tmp/'bryla';face=tmp/'twarz';full=tmp/'glowa';env=tmp/'miejsce'
    swept=tmp/'ruch';parts=tmp/'zlozenie';read=tmp/'odczyt'
    q=out/'pomiary';view=out/'widoki';q.mkdir(exist_ok=True);view.mkdir(exist_ok=True)
    wires=k/'dane/ToF-przepust.json'
    if a.etap in ('ksztalt','wszystko'):
        run('extract_inputs',source,src,native=True)
        run('native_data',q/'parametry.json',ref/'wymiary-glowy.json',src)
        run('form',ref/'wymiary-glowy.json',form,.85)
        run('head_parts',form,face)
    if a.etap in ('montaz','wszystko'):
        run('joint_space',src,env)
        run('neck_install',form,face,src,env,full)
        run('moving_space',src,full,wires,swept)
        run('front_guard',src,full,swept,parts)
        run('yaw_apron',src,full,parts,swept)
        run('collar_entry',src,parts,swept)
        run('closing_collar',src,parts,swept)
    if a.etap in ('zapis','wszystko'):
        run('one_collar',parts,q/'spojnosc-kolnierza.json')
        model=out/'Glowa-Oli.FCStd'
        run('native_head',source,parts,q/'parametry.json',model,native=True)
        run('readback',model,read,native=True)
        run('print_bed',read,out/'STL')
        from concurrent.futures import ThreadPoolExecutor
        workers=ThreadPoolExecutor(max_workers=1)
        def images():
            run('render_native',model,view,ref,tmp/'scena',native=True)
            run('neck_board',tmp/'scena',tmp,view,q)
        rendered=workers.submit(images)
        run('outline_measure',read,ref,view)
        run('ear_measure',read/'Potylica.npz',q/'przekroje-uszu.json')
        run('surface_samples',read,q)
        run('section_board',read,q,view)
        run('cable',q);run('cable_fit',parts);run('check_joint',parts);run('stock_fit',parts)
        run('tof_route',src,wires,parts,q)
        run('tof_collar',parts,k/'dane/ToF-pod-kolnierzem.json',q/'zyly-przy-kolnierzu.json')
        run('shield_fit',src,parts,q)
        run('closing_metrics',parts,q)
        run('exact_contacts',src,read,q/'dokladne-styki.json')
        run('local_cores',src,k/'dane/ToF-przy-klipsie.json',q/'zyly-przy-klipsie.json')
        for f in ['kolizje-wstepne.json','osadzenie.json','csi-przekroje.json']:
            shutil.copyfile(parts/f,q/f)
        shutil.copyfile(read/'odczyt.json',q/'odczyt.json')
        run('install_order',src,parts,q)
        rendered.result();workers.shutdown()
if __name__=='__main__':main()










