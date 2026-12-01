"""One gently joined external skin under the lower nose edge. The axial bearing and
the removal footprint are fixed. The surface fit uses neighbouring side slopes."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from mesh_core import readmesh
from obwod import B,off,BACK
from geometria import ease
from podparcie_skrzydelek import projection,bottom

def run(maskpath,nosepath,out):
    base=np.load(maskpath);v=base['v'];f=base['f']
    mask=readmesh(maskpath).transform(BACK);cap=readmesh(nosepath).transform(BACK)
    projected=projection(cap,.265);ys=np.arange(-15.,15.001,.16);zs=np.arange(138.,161.81,.16)
    lip=np.array([bottom(projected,y) if abs(y)<11.70 else 160. for y in ys])
    Y,Z=np.meshgrid(ys,zs,indexing='ij')
    valid=(Z<lip[:,None]-.20)
    depth=np.zeros(Y.shape)
    for i,j in zip(*np.where(valid)):
        hits=mask.ray_cast([-330.,Y[i,j],Z[i,j]],[-242.,Y[i,j],Z[i,j]])
        if hits:depth[i,j]=hits[0].position[0]
    valid &= (depth < -291.7)
    # First-order moving least squares. The surface can reach the lower rim with
    # a free slope even where part of the sampling disc falls inside the socket.
    yy=Y/10.;zz=(Z-150.)/10.
    fields=[np.ones(yy.shape),yy,zz];G=np.empty(Y.shape+(3,3));rhs=np.empty(Y.shape+(3,))
    def smooth(a):return gaussian_filter(a,1.33/.16,mode='constant',truncate=3.6)
    for i in range(3):
        rhs[:,:,i]=smooth(fields[i]*(depth+298.)*valid)
        for j in range(3):G[:,:,i,j]=smooth(valid*fields[i]*fields[j])
    diag=np.arange(3);G[:,:,diag,diag]+=1.e-8
    coef=np.linalg.solve(G,rhs[...,None])[...,0]
    fair=-298.+coef[:,:,0]+yy*coef[:,:,1]+zz*coef[:,:,2]
    # Continue the narrow sagittal valley at its measured existing depth below,
    # bending only across the first few millimetres immediately below the nose.
    grid=RegularGridInterpolator((ys,zs),fair,bounds_error=False,fill_value=None)
    def line(y):return grid(np.c_[np.full_like(zs,y),zs])
    missing=.36-(line(0)-.5*(line(-1.5)+line(1.5)))
    fair+=np.exp(-.5*(Y/.82)**2)*missing[None,:]*ease((Z-142.)/2.5)
    interp=RegularGridInterpolator((ys,zs),fair,bounds_error=False,fill_value=None)
    def zone(p):
        x,y,z=p.T;l=np.interp(y,ys,lip);top=l-z
        field=np.full(len(p),-298.);roi=(abs(y)<14.)&(z>138.)&(z<161.8)
        field[roi]=interp(p[roi,1:])
        w=ease((13.5-abs(y))/2.)*ease((z-139.65)/3.)*ease((top+.15)/.55)*ease((9.8-top)/3.2)
        return w,field,roi
    ml=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
    tri=((v[f].mean(axis=1).astype(float)-off)@B);w,field,roi=zone(tri)
    reg=roi&(abs(tri[:,0]-field)<1.9)&(w>0)
    region=mn.faceBitSetFromBools(reg);opts=mr.RemeshSettings();opts.region=region
    opts.targetEdgeLen=.38;opts.frozenBoundary=True;opts.projectOnOriginalMesh=True
    opts.maxEdgeSplits=35000;opts.finalRelaxIters=2;opts.finalRelaxNoShrinkage=True
    assert mr.remesh(ml,opts);ml.pack()
    vv=mn.getNumpyVerts(ml).copy();ff=mn.getNumpyFaces(ml.topology).copy()
    p=(vv.astype(float)-off)@B;w,field,roi=zone(p)
    x=p[:,0]
    # The outer, first-hit graphite surface alone participates. The shaft, rear,
    # stock inner wall and upper brown edge are separated in either depth or Z.
    w*=roi*ease((1.50-abs(field-x))/.70)
    dx=w*(field-x);sel=abs(dx)>1.e-7
    vv[sel]=(vv[sel].astype(float)+dx[sel,None]*B[:,0]).astype('f')
    print('sampled facets',reg.sum(),'moved',sel.sum(),'max axial correction',abs(dx).max(),flush=True)
    np.savez_compressed(out,v=vv,f=ff)
if __name__=='__main__':
    import sys
    run(*map(Path,sys.argv[1:4]))
