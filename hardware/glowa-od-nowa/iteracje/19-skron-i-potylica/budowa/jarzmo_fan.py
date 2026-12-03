"""Remove a crossing of opposite skins at the end of one yoke machining land.
Face topology is retained. Solve for the minimum vertical displacement of
the original two remote fan vertices so upper and lower surfaces are ordered.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from shapely.geometry import Polygon
from podzial import intersections
def repair(v,f):
    w=v.astype(float).copy()
    h=intersections(v,f)
    if not len(h):return v
    ids=np.unique(f[h]); inds=[i for i in ids if -252<w[i,0]<-249]
    if len(inds)!=2:raise ValueError((h,inds))
    rows=[];gaps=[]
    for a,b in h:
        t,u=w[f[a]],w[f[b]]
        if np.cross(t[1]-t[0],t[2]-t[0])[2]<0:a,b=b,a;t,u=u,t
        assert np.cross(t[1]-t[0],t[2]-t[0])[2]>0 and np.cross(u[1]-u[0],u[2]-u[0])[2]<0
        region=Polygon(t[:,:2]).intersection(Polygon(u[:,:2]))
        for xy in region.exterior.coords:
            A=np.linalg.solve(np.vstack([t[:,:2].T,np.ones(3)]),[*xy,1.]);B=np.linalg.solve(np.vstack([u[:,:2].T,np.ones(3)]),[*xy,1.])
            row=np.array([A[f[a]==i].sum()-B[f[b]==i].sum() for i in inds])
            if abs(row).sum()<1.e-7:continue
            rows.append(row);gaps.append(A@t[:,2]-B@u[:,2]-.005*min(1,abs(row).sum()))
    C=np.array(rows);d=np.array(gaps)
    fit=minimize(lambda x:x@x,[0.,0.],jac=lambda x:2*x,constraints=[dict(type='ineq',fun=lambda x:d+C@x,jac=lambda x:C)],method='SLSQP',options=dict(ftol=1.e-13,maxiter=300))
    if not fit.success:raise ValueError(fit)
    w[inds,2]+=fit.x
    h=intersections(w,f)
    print('przesuniecia Z [mm]',inds,fit.x,'pozostale pary',h,flush=True)
    if len(h):raise ValueError(h)
    return w.astype('f')
if __name__=='__main__':
    import sys
    a=np.load(sys.argv[1]);v=repair(a['v'],a['f']);np.savez_compressed(sys.argv[2],v=v,f=a['f'])
