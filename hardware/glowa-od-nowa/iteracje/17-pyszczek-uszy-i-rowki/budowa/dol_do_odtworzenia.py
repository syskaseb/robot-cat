"""Build the paired muzzle and its mechanically pinned socket from C."""
from pathlib import Path
import numpy as np,sys,json,shutil,zipfile
import poduszki,osadzenie,stok_poduszki,siodelko,powierzchnia
def run(base,native,work):
    p=work/'owale';poduszki.build(base,p)
    raised=work/'podniesienie';osadzenie.build(base,p,raised)
    for n in ('Oko_Cam','Oko_ToF','Potylica'):shutil.copyfile(base/(n+'.npz'),raised/(n+'.npz'))
    with zipfile.ZipFile(native) as archive:
        for n in ('Maska','Potylica'):
            a=np.frombuffer(archive.read('I10_'+n+'_kolor'),offset=4,dtype='u1').reshape(-1,4)
            np.save(raised/(n+'-rgba.npy'),a)
    slope=work/'stok';stok_poduszki.run(raised,slope)
    clean=work/'stok-czysty';siodelko.run(p,slope,clean)
    mouth=work/'podparcie';powierzchnia.run(clean,mouth)
    result=work/'dol';siodelko.run(clean,mouth,result)
    return result
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
