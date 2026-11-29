"""Classify MeshLib reports using exact rational predicates on the stored float vertices."""
from fractions import Fraction as Q
from pathlib import Path
import json,sys,numpy as np,trimesh
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def crossing(a,b,da,db):return tuple((db*x-da*y)/(db-da) for x,y in zip(a,b))
def triple(tri):return cross(sub(tri[1],tri[0]),sub(tri[2],tri[0]))
def section(points,dist):
    out=[p for p,d in zip(points,dist) if d==0]
    for i in range(3):
        j=(i+1)%3
        if dist[i]*dist[j]<0:out.append(crossing(points[i],points[j],dist[i],dist[j]))
    return out
def coords(p):return list(map(float,p))
def classify(a,b):
    common=set(a)&set(b)
    na,nb=triple(a),triple(b)
    if not any(na) or not any(nb):return 'zerowe_pole',[],0.
    da=[dot(sub(x,b[0]),nb) for x in a];db=[dot(sub(x,a[0]),na) for x in b]
    if not any(da):
        out=a
        for i in range(3):
            edge=sub(b[(i+1)%3],b[i])
            ds=[dot(cross(edge,sub(x,b[i])),nb) for x in out];clipped=[]
            for j,x in enumerate(out):
                k=(j+1)%len(out)
                if ds[j]>=0:clipped.append(x)
                if ds[j]*ds[k]<0:clipped.append(crossing(x,out[k],ds[j],ds[k]))
            out=list(dict.fromkeys(clipped))
        if len(out)>=3:
            area=np.linalg.norm(np.sum([np.array(coords(cross(sub(out[j],out[0]),sub(out[j+1],out[0])))) for j in range(1,len(out)-1)],axis=0))*.5
            if area:return 'nakladanie_w_plaszczyznie',list(map(coords,out)),float(area)
    else:
        sa=section(a,da);sb=section(b,db);axis=int(np.argmax([abs(t) for t in cross(na,nb)]))
        if not sa or not sb:return 'rozlaczne',[],0.
        by=lambda p:p[axis]
        lo=max(min(sa,key=by),min(sb,key=by),key=by);hi=min(max(sa,key=by),max(sb,key=by),key=by)
        out=[lo,hi] if by(lo)<=by(hi) else []
    if not out:return 'rozlaczne',[],0.
    unique=list(dict.fromkeys(out))
    if len(unique)==1:return ('tylko_wspolny_wierzcholek' if unique[0] in common else 'styk_punktowy'),[coords(unique[0])],0.
    length=max(np.linalg.norm(np.array(coords(sub(p,q)))) for p in unique for q in unique)
    return ('wspolna_krawedz' if set(unique)<=common else 'przeciecie_odcinkowe'),list(map(coords,unique)),float(length)
def scan(v,f):
    m=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'));rows=[]
    for h in mr.findSelfCollidingTriangles(m):
        i,j=int(h.aFace),int(h.bFace)
        a,b=[[tuple(Q(float(s)) for s in p) for p in tri] for tri in v[f[[i,j]]]]
        t,p,z=classify(a,b)
        rows.append(dict(sciany=[i,j],wspolne_wezly=len(set(f[i])&set(f[j])),rodzaj=t,punkty=p,mm_lub_mm2=z))
    from collections import Counter
    return dict(liczby=dict(Counter(r['rodzaj'] for r in rows)),pary=rows)
if __name__=='__main__':
    src,bed,out=map(Path,sys.argv[1:4]);ori=json.loads((bed/'orientacje.json').read_text());res={}
    for n in ('Jarzmo','Potylica','Kolnierz_staly'):
        a=np.load(src/(n+'.npz'));s=trimesh.load_mesh(bed/(n+'.stl'),process=True)
        res[n]={'FCStd_XYZ':scan(a['v'],a['f']),'STL_na_stole_XYZ':scan(s.vertices,s.faces),'macierz_na_stol':ori[n]['macierz_na_stol']}
        print(n,{k:v['liczby'] for k,v in res[n].items() if isinstance(v,dict)},flush=True)
    out.write_text(json.dumps(res,indent=1),encoding='utf8')
