"""Digital checks in the actual reopened assembly and relocated nose insertion frame."""
from pathlib import Path
import numpy as np,json,sys
from mesh_core import readmesh,M
from stock_fit import collision
from head_parts import eye_coordinate,local_field,transform
from stok import TO_WORLD,TO_LOCAL
from osadzenie import R,T
from montaz import translation,local_sections
from rygiel import swept
from rygiel_test import test
from obwod import B,off,BACK
def run(base,selected,oem,out):
    parts={n:readmesh(selected/(n+'.npz')) for n in ('Maska','Potylica','Nos','Rygiel_nosa','Jarzmo','Oko_Cam','Oko_ToF')}
    for n in ('Oko_Cam','Oko_ToF','Jarzmo'):
        a=np.load(base/(n+'.npz'));b=np.load(selected/(n+'.npz'))
        assert np.array_equal(a['v'][a['f']],b['v'][b['f']])
    test(selected,out/'wsuw.json')
    # Both original insertion and the nose-only proof are reported in the
    # rigid installation frame. The cap, shaft and locking key have one pose.
    old_frame=np.c_[R.T,-R.T@T]
    nose,pin,mask=[parts[n] for n in ('Nos','Rygiel_nosa','Maska')]
    print("Wsuw sprawdzony",flush=True)
    data=dict(styk={},policzek_i_osadzenie=local_sections(mask.transform(old_frame),nose.transform(old_frame)),pola={},elementy_optyczne={},rygiel_w_osadzonym_nosie={})
    for n,s in parts.items():
        if n!='Maska':data['styk'][n]=[collision(mask,s),mask.min_gap(s,1.)]
    for eye in ('Cam','ToF'):
        eye_B,q,_=eye_coordinate(eye);field=transform(local_field(eye),eye_B,q)
        data['pola'][eye]={n:collision(p,field) for n,p in parts.items() if n in ('Maska','Potylica','Nos','Rygiel_nosa')}
    for d in (0.,.1,.2,.3,.5,1.,2.):
        data['rygiel_w_osadzonym_nosie'][str(d)]=collision(pin,nose.translate(-d*B[:,0]))
    print('Podparcie i kierunek zatrzasku sprawdzone',flush=True)
    local_pin=pin.transform(BACK)
    sw1=swept(local_pin,[0,0,0],[0,16,0]).transform(np.c_[B,off])
    sw2=swept(local_pin,[0,16,0],[92,16,0]).transform(np.c_[B,off])
    for key in ('Jarzmo','Potylica','Oko_Cam','Oko_ToF'):
        m=parts[key]
        data.setdefault('przestrzen_wyjmowania_rygla',{})[key]=dict(bok_mm3=collision(sw1,m),tyl_mm3=collision(sw2,m))
    min_gap=1000.
    for file in sorted(oem.glob('*.npz')):
        print(file.stem,flush=True)
        if file.stem=='D21_Camera_OEM':
            a=np.load(file);solids=[M.hull_points(np.unique(v,axis=0)) for v in np.split(a['v'],np.cumsum(a['counts'])[:-1])]
        else:solids=[readmesh(file)]
        data['elementy_optyczne'][file.stem]={name:sum(collision(part,s) for s in solids) for name,part in [('Maska',mask),('Nos',nose),('Rygiel',pin),('droga_boczna',sw1),('droga_tylna',sw2)]}
        for s in solids:min_gap=min(min_gap,nose.min_gap(s,4.))
    data['nos_do_zakupionych_mm_z_odcieciem_4mm']=min_gap
    (out/'mechanika.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    print('extraction',data['przestrzen_wyjmowania_rygla'],'optics maxima',[max(v.values()) for v in data['elementy_optyczne'].values()],'nose gap',min_gap,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
