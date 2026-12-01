"""Coupled graphite return and two short entry reliefs for the visible alar wings.
The upper socket, lower facial field outside the connection and the rear bearing
are taken from the accepted U3 mask. All lengths are in the nose insertion frame.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from mesh_core import readmesh
from obwod import B,off,BACK
from stok import SEAT
from geometria import ease
from gorny_brzeg import band
from podparcie_skrzydelek import projection,bottom,first
import manifold3d as mf

def generate(base,plug,out):
    base,plug,out=map(Path,(base,plug,out))
    stock=readmesh(base/'Maska.npz');old=readmesh(base/'Nos.npz').transform(BACK)
    cap=readmesh(plug).transform(BACK);mask=stock.transform(BACK)
    old_edge=projection(old,0.)
    new_edge=projection(cap,.265)
    from profil_powrotu import sections
    addition,trim=sections(mask,old_edge,new_edge,SEAT)
    frame=np.c_[B,off]
    fill=band(addition).transform(frame);cut=band(trim).transform(frame)
    result=(stock+fill)-cut
    bodies=sorted(result.decompose(),key=lambda m:abs(m.volume()),reverse=True)
    print('components',[(p.num_tri(),round(p.volume(),7)) for p in bodies[:12]],flush=True)
    assert all(abs(piece.volume())<1.e-6 and piece.num_tri()<16 for piece in bodies[1:])
    mesh=bodies[0].to_mesh();v0=mesh.vert_properties[:,:3];f0=mesh.tri_verts
    v,idx=np.unique(v0,axis=0,return_inverse=True);f=idx[f0];f=f[(f!=np.roll(f,1,axis=1)).all(1)].astype('i')
    np.savez_compressed(out,v=v,f=f)
    print('delta mask mm3',result.volume()-stock.volume(),'planes',len(addition),flush=True)

if __name__=='__main__':
    import sys
    generate(*sys.argv[1:4])
