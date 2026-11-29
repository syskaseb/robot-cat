"""Physical shapes, unchanged pinna, mating hardware and actual intersecting triangle pairs."""
import json,sys,zipfile
from pathlib import Path
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from pysk import R,PIVOT,MOVE,rigid
from nasady import clearance
from mesh_core import readmesh
from head_parts import eye_coordinate,local_field,transform
from stock_fit import collision

def run(pkg,old,new,model,report):
    d={};result={}
    for name in ('Maska','Potylica','Nos','Rygiel_nosa'):
        rows=[]
        for folder in (old,new):
            with np.load(folder/(name+'.npz')) as m:v=m['v'];f=m['f']
            solid=mn.meshFromFacesVerts(f,v)
            pairs=mr.findSelfCollidingTriangles(solid)
            rows.append({'pary':len(pairs),'id':[[int(p.aFace),int(p.bFace)] for p in pairs],'punkty_mm':[np.round(v[f[int(p.aFace)]].mean(0).astype(float),4).tolist() for p in pairs][:30]})
            if folder==old:before=v.copy()
        d[name]=rows
        if name in ('Nos','Rygiel_nosa'):
            result[name]={'blad_wzgledem_bryly_sztywnej_mm':float(np.abs(rigid(before.astype(float))-v).max())}
        if name=='Potylica':
            x,y,z=before.T;c=clearance(x,y,z)
            ear=(z>=246)|((z>=209)&(c<=1.6))
            delta=v-before
            result['ucho']={'wierzcholki':int(ear.sum()),'maks_delta_mm':float(np.linalg.norm(delta[ear],axis=1).max())}
            result['najwieksze_wysuniecie_tylu_mm']=float(delta[:,0].max())
        if name in ('Potylica','Maska'):
            from model import transform as skin_pose
            result.setdefault('policzek',{})[name]=float(np.abs(skin_pose(name,before.astype(float))[:,1]-before[:,1]).max())
    fields={}
    for name in ('Cam','ToF'):
        B,p,_=eye_coordinate(name);field=transform(local_field(name),B,p)
        fields[name]={n:round(collision(field,readmesh(new/(n+'.npz'))),6) for n in ('Maska','Nos','Potylica','Rygiel_nosa')}
    orig=pkg/'iteracje/05-potylica-zakladka/Glowa-Oli-I5.FCStd'
    with zipfile.ZipFile(orig) as a,zipfile.ZipFile(model) as b:
        changes=[n for n in a.namelist() if a.getinfo(n).CRC!=b.getinfo(n).CRC]
    result.update(pary_przecinajacych_sie_scian_I5_I6=d,pola_mm3=fields,wpisy_FCStd=changes)
    report.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
