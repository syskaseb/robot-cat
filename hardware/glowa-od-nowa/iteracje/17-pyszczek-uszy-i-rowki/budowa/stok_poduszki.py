"""One oblique bicubic panel on each upper pad, fitted through the broad cheek and bridge."""
from pathlib import Path
import numpy as np,sys,json,shutil
from scipy.spatial import cKDTree
from scipy.interpolate import RectBivariateSpline,BSpline
from mesh_core import readmesh
from geometria import ease
O=np.array([-280.,0.,169.]);N=np.array([-.46,0.,.888]).astype(float);N/=np.linalg.norm(N);T=np.cross([0,1.,0.],N)
def control(axis,knots):
    k=np.r_[[axis.min()]*4,knots,[axis.max()]*4]
    return BSpline.design_matrix(axis,k,3,extrapolate=False).toarray()
def run(base,out):
    out.mkdir(parents=True,exist_ok=True)
    for name in ['Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz']:shutil.copyfile(base/name,out/name)
    m=readmesh(base/'Maska.npz');a=np.load(base/'Maska.npz');v=a['v'].astype(float);f=a['f']
    ta=np.arange(-25.,26.,.5);ya=np.arange(5.,54.,.5)
    P=O+ta[:,None,None]*T+ya[None,:,None]*[0,1.,0.]
    h=np.zeros(P.shape[:2]);valid=np.zeros_like(h,dtype=bool)
    for ind in np.ndindex(h.shape):
        o=P[ind];hits=m.ray_cast(o+20*N,o-25*N)
        if hits:
            hit=hits[0];h[ind]=(np.array(hit.position)-o)@N
            valid[ind]=hit.normal@N>.20 and -13.<h[ind]<12.
    bt=control(ta,[-14.,-4.,7.,17.]);by=control(ya,[14.,24.,35.,45.])
    basis=(bt[:,None,:,None]*by[None,:,None,:]).reshape(h.size,-1)
    A=basis[valid.ravel()];z=h[valid];weights=np.ones(len(z))
    # Robust fit rejects the saddle lip, mounting holes and grazing flank.
    for _ in range(5):
        c=np.linalg.lstsq(A*weights[:,None],z*weights,rcond=1e-10)[0]
        weights=(1+((A@c-z)/.9)**2)**(-.25)
    goal=(basis@c).reshape(h.shape)
    # Extend heights across excluded apertures only for interpolation. Their
    # actual landed surfaces are protected below.
    from scipy.ndimage import distance_transform_edt
    idx=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    measured=h[tuple(idx)]
    t=(v-O)@T;y=abs(v[:,1]);d=(v-O)@N
    tc=t.clip(ta[0],ta[-1]);yc=y.clip(ya[0],ya[-1])
    before=RectBivariateSpline(ta,ya,measured).ev(tc,yc)
    after=RectBivariateSpline(ta,ya,goal).ev(tc,yc)
    # Both sides of the skin follow one displacement wherever stock allows.
    w=ease((t+23)/7)*ease((20-t)/9)*ease((y-6)/7)*ease((46-y)/9)*ease((d-before+14)/9)*ease((before+3-d)/2)
    for n,r0,r1 in [('Nos',.8,3.8),('Rygiel_nosa',2.,5.),('Oko_Cam',1.8,5.),('Oko_ToF',1.8,5.)]:
        b=np.load(base/(n+'.npz'));tri=b['v'][b['f']]
        tree=cKDTree(np.concatenate([b['v'],tri.mean(1),(.5*(tri+np.roll(tri,1,axis=1))).reshape(-1,3)]))
        w*=ease((tree.query(v)[0]-r0)/(r1-r0))
    delta=w*4.5*np.tanh((after-before)/4.5);u=v+delta[:,None]*N
    np.savez_compressed(out/'Maska.npz',v=u.astype('f'),f=f)
    shutil.copyfile(base/'Maska-rgba.npy',out/'Maska-rgba.npy')
    print('Blend range mm',delta.min(),delta.max(),'vertices',np.count_nonzero(delta),flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
