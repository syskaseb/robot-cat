"""Separate each folded triangle fan using the existing supporting plane.
The geometry and ordering of all faces remain fixed outside five local
vertices. The average displacements are minimized in assembly millimetres.
"""
import numpy as np
from scipy.optimize import minimize
def resolve(v,f):
    w=v.astype(float).copy()
    def side(p,tr):
        a,b,c=tr;n=np.cross(b-a,c-a)
        return ((p-a)@n)/np.linalg.norm(n)
    # Each row names the fixed triangle plane, the tested vertex and the
    # side occupied by the rest of the fan. A small positive distance
    # keeps the crossing separated after the binary STL round trip.
    groups=[
        ([67596],[(32964,67596,1)]),
        ([72339],[(34270,72339,1)]),
    ]
    for indices,conditions in groups:
        ids=np.array(indices);original=w[ids].copy()
        def distances(x):
            w[ids]=original+x.reshape(-1,3)
            return np.array([sign*side(w[i],w[f[tri]])-.002 for tri,i,sign in conditions])
        result=minimize(lambda x:.5*x@x,np.zeros(3*len(ids)),method='SLSQP',
                        jac=lambda x:x,constraints=[dict(type='ineq',fun=distances)],
                        options=dict(ftol=1.e-11,maxiter=100))
        if min(distances(result.x)) < -1.e-7:raise ValueError(result)
        w[ids]=original+result.x.reshape(-1,3)
    # The third small fan lies on the continuous underside of the occiput.
    # Two skinny triangles project backwards on its tangent plane. Move the
    # three interior vertices IN that plane, keeping the surrounding ring fixed.
    ids=np.array([4142,4955,5776]);ring=f[np.isin(f,ids).any(1)]
    tri=w[ring]
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]).sum(0);normal/=np.linalg.norm(normal)
    lateral=np.cross(normal,[1.,0.,0.]);lateral/=np.linalg.norm(lateral)
    basis=np.array([lateral,np.cross(normal,lateral)])
    original=w[ids].copy()
    def positive(x):
        w[ids]=original+x.reshape(-1,2)@basis
        t=w[ring]
        return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])@normal-.002
    res=minimize(lambda x:.5*x@x,np.zeros(2*len(ids)),jac=lambda x:x,
                 method='SLSQP',constraints=[dict(type='ineq',fun=positive)],
                 options=dict(ftol=1.e-11,maxiter=120))
    if min(positive(res.x)) < -1.e-7:raise ValueError(res)
    return w.astype('f')
