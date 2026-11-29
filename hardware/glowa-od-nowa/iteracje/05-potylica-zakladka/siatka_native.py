"""Compare FreeCAD's triangle diagnostics on saved documents and oriented prints."""
from pathlib import Path
import json,sys,zipfile
import FreeCAD as A, Mesh
import numpy as np

def run(original,model,bed,out):
    entries=json.loads((bed/'orientacje.json').read_text());docs=[A.openDocument(str(q.resolve())) for q in (original,model)]
    with zipfile.ZipFile(original) as a,zipfile.ZipFile(model) as b:
        if a.namelist()!=b.namelist() or b.testzip():raise ValueError('FCStd ZIP')
        result={'zmienione_wpisy_FCStd':[n for n in a.namelist() if a.read(n)!=b.read(n)],'czesci':{}}
        if len(result['zmienione_wpisy_FCStd'])!=2:raise ValueError(result)
    for n,orientation in entries.items():
        modes=[('I4',docs[0].getObject(n).Mesh),('I5',docs[1].getObject(n).Mesh),('STL',Mesh.Mesh(str((bed/(n+'.stl')).resolve())))]
        rows={};prior=None
        for tag,m in modes:
            seg=np.array([[list(v) for v in s[2:]] for s in m.getSelfIntersections()]).reshape(-1,2,3)
            if tag=='STL':
                t=np.array(orientation['macierz_na_stol'])
                seg=(seg-t[:,3])@t[:,:3]
            lengths=np.linalg.norm(seg[:,0]-seg[:,1],axis=1);centers=seg.mean(1)
            local=(centers[:,0]>-202)&(centers[:,0]<-121)&(centers[:,2]>94)&(centers[:,2]<160)&(abs(centers[:,1])>35)
            if prior is None:prior=centers
            distance=np.min(np.linalg.norm(centers[:,None]-prior[None,:],axis=-1),axis=1) if len(prior) else np.full(len(centers),np.inf)
            fresh=local&(distance>.08)
            rows[tag]={'zamkniety':m.isSolid(),'skladowe':m.countComponents(),'niemanifold':m.hasNonManifolds(),'trojkaty':m.CountFacets,'wszystkie_wskazania_FreeCAD':len(seg),'wskazania_w_strefie':int(sum(local)),'odlegle_od_wskazan_I4_w_strefie':int(sum(fresh)),'najdluzszy_odcinek_takiego_wskazania_mm':max(lengths[fresh],default=0)}
            if not m.isSolid() or m.countComponents()!=1 or m.hasNonManifolds():raise ValueError((n,tag,rows[tag]))
        result['czesci'][n]=rows
    for d in docs:A.closeDocument(d.Name)
    out.write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
