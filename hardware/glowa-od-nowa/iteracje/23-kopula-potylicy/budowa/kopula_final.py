"""One obliquely parameterised posterior panel on an unaltered moving neck seat."""
from pathlib import Path
import numpy as np,sys,json
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
import manifold3d as mf
from mesh_core import readmesh
from podzial import intersections,rgba
from panel import slab,ease

def build(source,native,out):
    out.mkdir(exist_ok=True,parents=True)
    file=source/'Potylica.npz';base=readmesh(file)
    step=.65
    y=np.arange(-128,129)*step;t=np.arange(-90,98)*step
    Y,T=np.meshgrid(y,t,indexing='ij')
    a=np.deg2rad(28.)
    c,s=np.cos(a),np.sin(a)
    def world(n,u,v):return [-170+c*n-s*v,u,215+s*n+c*v]
    raw=np.full(Y.shape,np.nan)
    for i,yy in enumerate(y):
        for j,tt in enumerate(t):
            hits=base.ray_cast(world(115.,yy,tt),world(-55.,yy,tt))
            if hits:
                x,_,z=hits[0].position
                raw[i,j]=(x+170)*c+(z-215)*s
    ok=np.isfinite(raw)
    ind=distance_transform_edt(~ok,return_distances=False,return_indices=True)
    old=raw[tuple(ind)]
    X,_,Z=world(old,Y,T)
    # Oblique rays are regular at the crown. The ellipsoid sets the middle
    # of the panel; collar and ear silhouettes set its actual trim boundary.
    cx,cz=-199.5,180.
    rx,ry,rz=64.,90.,83.7
    ox,_,oz=world(0,Y,T)
    qa=(c/rx)**2+(s/rz)**2
    qb=c*(ox-cx)/rx**2+s*(oz-cz)/rz**2
    qc=((ox-cx)/rx)**2+((oz-cz)/rz)**2+(Y/ry)**2-1.
    disc=qb**2-qa*qc
    ell=(-qb+np.sqrt(np.maximum(disc,0)))/qa
    side=abs(Y)
    # Real free edge of the neck roof and the side return, above the swept
    # sleeve. The bearing and the lower corners at the fixed collar are stock.
    region=(ok & (disc>0) & (X> -209+20*ease((side-14)/41)) & (side<81)
            & (Z+.0062*side**2>204.0) & (T> -30.0) & (Z>181.5+5.*ease((side-72)/8)))
    d=distance_transform_edt(region)*step
    exterior=distance_transform_edt(~region)*step
    # Discrete minimum-bending extension, with fixed heights and slopes at
    # the stock perimeter and the analytical crown. No high-frequency targets
    # from the old diagonal facets enter the interior of the panel.
    target=old.copy()
    core=d>=13.0
    target[core]=ell[core]
    free=(d>1.3)&~core
    ny,nt=old.shape
    def laplace(n):return sparse.diags([np.ones(n-1),-2*np.ones(n),np.ones(n-1)],[-1,0,1],format='csr')
    L=sparse.kronsum(laplace(nt),laplace(ny),format='csr')
    A=(L@L-.022*L).tocsr()
    ids=np.flatnonzero(free);fixed=np.flatnonzero(~free)
    target.flat[ids]=spsolve(A[ids,:][:,ids],-(A[ids,:][:,fixed]@target.flat[fixed]))
    # Slabs oriented along the same oblique rays keep existing internal
    # faces fixed. Backing connects the new wall to actual stock, whilst the
    # cutting tool is lifted clear outside the common tangent transition.
    fade=ease(d/4.5)
    tol=.7*(1-fade)
    upper=target+tol+110*ease(exterior/3.5)
    bottom=np.minimum(old-1.6,target-4.3)
    backing=np.maximum(bottom,target+.85-28.*fade)
    top=target+.26*fade-tol
    rot=np.array([[c,0,-s,-170],[0,1,0,0],[s,0,c,215]])
    def tool(low,high):return slab(y,t,low,high).transform(rot)
    add=tool(-88.,top)^tool(backing,135.)
    from ochrona import ear_stock
    shield=ear_stock(np.load(file),rgba(native,'Potylica'))
    cutter=tool(upper,140.)
    shape=(base+(add-shield))-(cutter-shield)
    comps=sorted(shape.decompose(),key=lambda m:-m.volume())
    print('components',[(round(q.volume(),6),q.num_tri()) for q in comps][:14],flush=True)
    m=comps[0].set_tolerance(.00025).simplify(.00032)
    mesh=m.to_mesh();v=np.asarray(mesh.vert_properties[:,:3]);f=np.asarray(mesh.tri_verts,dtype='i')
    src=np.load(file);near=cKDTree(src['v'][src['f']].mean(1)).query(v[f].mean(1))[1]
    from szwy import remove_flat_fans
    colors=rgba(native,'Potylica')[near]
    f,colors=remove_flat_fans(v,f,colors)
    used, remapped=np.unique(f.ravel(),return_inverse=True)
    v=v[used]
    f=remapped.reshape(-1,3).astype('i')
    np.save(out/'Potylica-rgba.npy',colors)
    np.savez_compressed(out/'Potylica.npz',v=v,f=f)
    hit=intersections(v,f);print('mesh',len(v),len(f),'pairs',len(hit),flush=True)
    if len(hit):print('where',v[f[hit[:10,0]]].mean(1).round(2),flush=True)
    np.savez_compressed(out/'pole.npz',y=y,t=t,old=old,target=target,region=region)
if __name__=='__main__':build(*map(Path,sys.argv[1:4]))
