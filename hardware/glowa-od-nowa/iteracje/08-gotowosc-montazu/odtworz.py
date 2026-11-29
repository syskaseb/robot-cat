"""Regenerate the selected head-side guard and its assembly checks from the I7 checkout."""
import argparse,os,shutil,subprocess,sys
from pathlib import Path
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for n in ('praca','wynik','freecad-python'):parser.add_argument('--'+n,type=Path,required=True)
 args=parser.parse_args();here=Path(__file__).resolve().parent;pkg=here.parents[1]
 p7=here.parent/'07-nasada-nosa';src=p7/'Glowa-Oli-I7.FCStd';core=pkg/'konstrukcja'
 scratch=args.praca.resolve();out=args.wynik.resolve();fc=args.freecad_python.resolve()
 if scratch==out or any(d==pkg or pkg in d.parents for d in (scratch,out)):raise ValueError('Podać różne katalogi poza pakietem.')
 model=out/'Glowa-Oli-I8.FCStd'
 if model.exists():raise FileExistsError(model)
 for d in (out,scratch):d.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy()
 for k in ('TEMP','TMP','FREECAD_USER_HOME','MPLCONFIGDIR'):env[k]=str(scratch)
 env.update(PYTHONDONTWRITEBYTECODE='1',VTK_SMP_MAX_THREADS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
 env['PYTHONPATH']=os.pathsep.join([str(core),str(here.parent/'06-profil'),env.get('PYTHONPATH','')])
 def run(exe,script,*args):subprocess.run([str(exe),'-B',str(script),*map(str,args)],check=True,env=env,cwd=scratch)
 py=sys.executable
 base=scratch/'i7';new=scratch/'i8';world=scratch/'oslona';scene=scratch/'scena';plate=scratch/'stol'
 run(fc,core/'readback.py',src,base);run(py,here/'oslona.py',base,world)
 run(fc,here/'zapis.py',src,world,model);run(fc,core/'readback.py',model,new)
 plate.mkdir(exist_ok=True);shutil.copyfile(new/'Oslona_Yaw.npz',plate/'Oslona_Yaw.npz');run(py,core/'print_bed.py',plate,out/'STL')
 run(fc,core/'render_native.py',src,scratch/'widoki-I7',pkg/'referencja',scene);run(fc,core/'render_native.py',model,out/'widoki',pkg/'referencja')
 for tag,folder in [('I7',base),('I8',new)]:run(py,here/'kamery.py',scene,folder,scratch/'bez-podmian',scratch/('pozy-'+tag),pkg)
 run(py,here/'plansza.py',pkg,scratch/'widoki-I7',out/'widoki',scratch/'pozy-I7',scratch/'pozy-I8',out)
 run(py,here/'sekcje.py',base,new,scene,out/'Przekroje-I7-I8.png')
 run(py,here/'odczyt_modelu.py',p7,base,new,scene,out)
 run(py,here/'ciagly.py',base,new,scene,out/'ruch.json')
 run(py,here/'proby.py',pkg,base,new,scene,out/'przewody.json')
 run(py,here/'przejscie.py',new/'Oslona_Yaw.npz',out/'przelotka.json')
 run(py,here/'styki.py',base,scene,new/'Oslona_Yaw.npz',out/'przeciecia.json')
 run(py,here/'wsuw.py',base,new,scene,out/'wsuw.json')
 run(py,here/'wsuw_F0.py',new,scene,out/'wsuw-F0.json')
 run(py,here/'zlozenie.py',base,new,scene,world/'Oslona_Yaw.stl',out/'zlozenie.json')
 run(py,here/'krycie.py',base,new,scene,out/'krycie.json')
if __name__=='__main__':main()
