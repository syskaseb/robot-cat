"""Compare reopened assemblies, the target cheek sections and the released mask."""
import json,sys,hashlib,zipfile
from pathlib import Path
import numpy as np,trimesh
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from pomiar import solid
from policzek import C,N,U
from head_parts import transform,eye_coordinate,local_field
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hits(v,f):return len(mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(np.asarray(f,'i'),np.asarray(v,'f'))))
def run(base,model,old,new,stl,out):
    with zipfile.ZipFile(base) as a,zipfile.ZipFile(model) as b:
        assert a.namelist()==b.namelist() and b.testzip() is None
        changes=[n for n in a.namelist() if a.getinfo(n).CRC!=b.getinfo(n).CRC]
        assert len(changes)==1 and changes[0].endswith('.bms'),changes
    for p in old.glob('*.npz'):
        if p.stem!='Maska':assert sha(p)==sha(new/p.name)
    a,b=[np.load(p/'Maska.npz') for p in [old,new]]
    # FreeCAD indexes can change when a Mesh::Feature is replaced. Compare in facet order.
    fa,fb=a['f'],b['f'];va,vb=a['v'],b['v']
    av,bv=va[fa],vb[fb]
    delta=np.linalg.norm(bv-av,axis=2);moved=delta.max(1)>0.
    assert np.array_equal(va.min(0),vb.min(0)) and np.array_equal(va.max(0),vb.max(0))
    before,after=[solid(p/'Maska.npz') for p in [old,new]]
    rel={'native_sha256':sha(model),'stl_sha256':sha(stl),'zmieniony_wpis':changes,'zmienione_trojkaty':int(moved.sum()),'wszystkie_trojkaty':len(fb),'maks_delta_mm':float(delta.max()),'zakres_zmienionych_wezlow':[bv[delta>0].min(0).tolist(),bv[delta>0].max(0).tolist()],'przekroje':[]}
    zgrid=np.arange(138.,166.,2)
    walls=[]
    for side in (-1,1):
        mirror=np.array([1.,side,1.])
        for u in (-12.,-6.,0.,6.,12.):
            row={'strona_Y':side,'U_mm':u,'Z_mm':zgrid.tolist()}
            for name,mask in [('I11',before),('I12',after)]:
                normal=N*mirror
                dep=[]
                for z in zgrid:
                    p=(C+u*U+[0,0,z])*mirror
                    h=mask.ray_cast(p+45*normal,p-65*normal)[0]
                    dep.append(float((h.position-p)@normal))
                    pos,n=np.array(h.position),np.array(h.normal)
                    wh=mask.ray_cast(pos+.03*n,pos-35*n)
                    if len(wh)>=2:walls.append([side,u,z,name,float(np.linalg.norm(wh[1].position-pos))])
                angles=np.degrees(np.arctan(np.diff(dep)/2))
                row[name]={'odleglosci_mm':dep,'styczne_stopnie':angles.tolist(),'maks_obrot_na_2mm':float(abs(np.diff(angles)).max()),'calkowity_obrot':float(np.abs(np.diff(angles)).sum())}
            rel['przekroje'].append(row)
    rel['scianki_normalne_probki']=walls
    stock=trimesh.load_mesh(stl,process=True)
    assert stock.is_watertight and stock.is_winding_consistent and stock.body_count==1
    rel['przeciecia_native_STL']=[hits(vb,fb),hits(stock.vertices,stock.faces)]
    assert rel['przeciecia_native_STL']==[0,0]
    rel['osadzenie_i_pola']={}
    for n in ['Nos','Oko_Cam','Oko_ToF','Rygiel_nosa','Jarzmo','Potylica']:
        part=solid(new/(n+'.npz'));rel['osadzenie_i_pola'][n]=[[float((m^part).volume()),float(m.min_gap(part,4.0))] for m in [before,after]]
    for n in ['Cam','ToF']:
        basis,q,_=eye_coordinate(n);field=transform(local_field(n),basis,q)
        rel['osadzenie_i_pola']['pole_'+n]=float((after^field).volume())
    out.write_text(json.dumps(rel,indent=1),encoding='utf8')
    print(rel['zmienione_trojkaty'],rel['maks_delta_mm'],rel['osadzenie_i_pola'],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
