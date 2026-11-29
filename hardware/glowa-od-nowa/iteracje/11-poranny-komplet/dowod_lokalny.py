"""Two-sided bound on the changed facets: orthogonal projection onto each source facet.
The destination triangles cover the entire projected source with a bounded normal separation.
"""
from pathlib import Path
import sys,json,numpy as np,trimesh
from scipy.spatial import cKDTree
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
def canonical(f):
    f=np.sort(f,axis=1).astype(np.int64)
    return (f[:,0]*1000000+f[:,1])*1000000+f[:,2]
def bound(src,dst,ids):
    tree=dst.triangles_tree;triangles=dst.triangles;maximum=0.
    for tri in src.triangles[ids]:
        a,b,c=tri;n=np.cross(b-a,c-a);area=np.linalg.norm(n)
        if area<1.e-12:raise ValueError('Degenerate source')
        n/=area;h=b-a;h=h/np.linalg.norm(h);basis=np.stack([h,np.cross(n,h),n]).T
        xy=((tri-a)@basis)[:,:2];face=Polygon(xy)
        near=list(tree.intersection(np.r_[tri.min(0)-.036,tri.max(0)+.036]))
        covers=[]
        for t in (triangles[near]-a)@basis:
            poly=Polygon(t[:,:2])
            if poly.area<1.e-12 or not poly.intersects(face):continue
            part=poly.intersection(face)
            if part.is_empty or part.geom_type!='Polygon':continue
            coeff=np.linalg.solve(np.c_[t[:,:2],np.ones(3)],t[:,2]);qq=np.asarray(part.exterior.coords)
            dev=float(max(abs(np.c_[qq,np.ones(len(qq))]@coeff)))
            if dev<=.035:covers.append((dev,part))

        covers.sort(key=lambda k:k[0]);pieces=[];done=False
        for dev,p in covers:
            pieces.append(p)
            if unary_union(pieces).buffer(.000005).covers(face):
                maximum=max(maximum,dev+.000005);done=True;break
        if not done:
            from certyfikat import certify
            maximum=max(maximum,certify(tri,triangles[near]))
    return maximum
def section(m,center,axis):
    v=m.vertices;f=m.faces;t=m.triangles;d=t[:,:,axis]-center[axis];take=(d.min(1)<0)&(d.max(1)>0)&(t.min(1)<center+2).all(1)&(t.max(1)>center-2).all(1)
    pieces=[];idx=[a for a in range(3) if a!=axis];u,w=center[idx];window=box(u-1.5,w-1.5,u+1.5,w+1.5)
    for p,dd in zip(t[take],d[take]):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (dd[i]>0)!=(dd[j]>0):pts.append((p[i]+(p[j]-p[i])*dd[i]/(dd[i]-dd[j]))[idx])
        if len(pts)==2:
            line=LineString(pts).intersection(window)
            if line.geom_type=='LineString' and line.length>0:pieces.append(line)
    return pieces
def run(a,b,n,out):
    data=[np.load(p/(n+'.npz')) for p in (a,b)]
    old,new=[trimesh.Trimesh(d['v'],d['f'],process=False) for d in data]
    assert np.array_equal(old.bounds,new.bounds)
    dist,idx=cKDTree(old.vertices).query(new.vertices);assert dist.max()==0
    ident=cKDTree(old.vertices).query(old.vertices)[1];k,l=canonical(ident[old.faces]),canonical(idx[new.faces]);i=np.flatnonzero(~np.isin(k,l));j=np.flatnonzero(~np.isin(l,k))
    if not len(i) or not len(j):raise ValueError(n)
    print(n,'facets',len(i),len(j),flush=True)
    row={'zmienione_stare_nowe':[len(i),len(j)],'maks_przesuniecie_zachowanych_wezlow':dist.max(),'bbox_identyczny':True}
    row['gorne_granice_odleglosci_w_obie_strony_mm']=[bound(old,new,i),bound(new,old,j)]
    center=old.triangles[i[0]].mean(0);axis=int(np.argmin(abs(old.face_normals[i[0]])))
    lines=[section(m,center,axis) for m in (old,new)]
    assert all(lines)
    row['przekroj']={'os':axis,'XYZ_srodka':center.tolist(),'okno_mm':3,'odleglosc_Hausdorffa_mm':unary_union(lines[0]).hausdorff_distance(unary_union(lines[1])),'odcinki_stare_nowe':[[list(map(list,x.coords)) for x in ll] for ll in lines]}
    out.write_text(json.dumps(row,indent=1));print(n,row['gorne_granice_odleglosci_w_obie_strony_mm'],flush=True)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
