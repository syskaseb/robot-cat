"""Check support on each parent facet and compare self intersections in reopened native meshes."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def pairs(v,f):
    hits=mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(np.asarray(f,'i'),np.asarray(v,'f')))
    return {(min(int(h.aFace),int(h.bFace)),max(int(h.aFace),int(h.bFace))) for h in hits}
def run(base,old,new,split,stls,out):
    info={}
    for p in sorted(old.glob('*.npz')):
        n=p.stem;a=np.load(p);b=np.load(new/p.name)
        v,f=a['v'],a['f'];w,g=b['v'],b['f'];source=stls[n]
        assert hashlib.sha256((base/source['STL']).read_bytes()).hexdigest()==source['STL_SHA256']
        row={'STL_SHA256':source['STL_SHA256'],'nowy_NPZ_SHA256':hashlib.sha256((new/p.name).read_bytes()).hexdigest()}
        if n in ['Potylica','Maska']:
            parts=np.load(split/p.name);parents=parts['parent']
            assert np.array_equal(w[g],parts['v'][parts['f']])
            before=v[f].astype(float);after=w[g].astype(float)
            num=np.bincount(parents,minlength=len(f));assert num.min()>=1
            changed=num[parents]>1
            assert np.array_equal(after[~changed],before[parents[~changed]])
            tri=before[parents[changed]];kids=after[changed];u=tri[:,1]-tri[:,0];e=tri[:,2]-tri[:,0]
            normals=np.cross(u,e);area=np.linalg.norm(normals,axis=1)
            norm=normals/area[:,None]
            dev=np.abs(np.einsum('ijk,ik->ij',kids-tri[:,0,None,:],norm)).max()
            vec=np.cross(kids[:,1]-kids[:,0],kids[:,2]-kids[:,0])
            proj=np.einsum('ij,ij->i',vec,norm)
            assert proj.min()>0
            sumarea=np.bincount(parents[changed],weights=proj,minlength=len(f))
            area0=np.linalg.norm(np.cross(before[:,1]-before[:,0],before[:,2]-before[:,0]),axis=1)
            gap=np.max(abs(sumarea[num>1]-area0[num>1]))/2
            assert dev<.00005 and gap<.002
            original=pairs(v,f);current=pairs(w,g)
            inherited={(min(parents[i],parents[j]),max(parents[i],parents[j])) for i,j in current}
            assert original==inherited and len(current)==len(original),(n,original,inherited)
            assert np.array_equal(v.min(0),w.min(0)) and np.array_equal(v.max(0),w.max(0))
            row.update(stare_nowe_fasety=[len(f),len(g)],liczba_podzielonych=int((num>1).sum()),maks_odleglosc_od_plaszczyzny_mm=dev,maks_roznica_pola_podzialu_mm2=gap,pary_samoprzeciec_przed_po=[len(original),len(current)])
        else:assert np.array_equal(v,w) and np.array_equal(f,g)
        info[n]=row
    assert len(info)==9
    out.write_text(json.dumps(info,indent=2),encoding='utf8')
if __name__=='__main__':
    base,old,new,split,out=map(Path,sys.argv[1:6]);run(base,old,new,split,json.loads((base/'pliki.json').read_text(encoding='utf8'))['czesci'],out)
