"""Re-triangulate the cut plane and preserve the original posterior tongue and seat."""
from pathlib import Path
import sys
import numpy as np
import manifold3d as mf
from mesh_core import readmesh
from obwod import B,off,BACK
from stok import SEAT,CENTER
from skrzydelka import build
import tempfile

def prism(cross,x0,depth):
    return cross.extrude(depth).transform([[0,0,1,x0],[1,0,0,0],[0,1,0,0]])

def generate(base,dst):
    orig=readmesh(base).transform(BACK);plane=SEAT-1.6
    half=orig.trim_by_plane([-1.,0,0],-plane)
    mesh=half.refine_to_length(.35).to_mesh();v0=np.array(mesh.vert_properties[:,:3]);f=np.array(mesh.tri_verts)
    front_faces=~(abs(v0[f,0]-plane)<.00015).all(1)
    f=f[front_faces]
    # Source outline for the transformation is taken from the complete head of the slip-in part.
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        tmp=Path(tmp);np.savez(tmp/'in.npz',v=(v0@B.T+off).astype('f'),f=f)
        build(tmp/'in.npz',tmp/'out.npz')
        v=(np.load(tmp/'out.npz')['v'].astype(float)-off)@B
    onplane=abs(v0[:,0]-plane)<.00015
    v[onplane,0]=plane
    edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);_,ix,counts=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
    boundary=edges[ix[counts==1]];assert onplane[boundary].all()
    # Cap outline must run opposite to the exposed skin boundary.
    succ=dict((int(b),int(a)) for a,b in boundary);rings=[]
    while succ:
        start=next(iter(succ));ring=[start];p=succ.pop(start)
        while p!=start:ring.append(p);p=succ.pop(p)
        rings.append(np.array(ring))
    assert len(rings)==1
    loop=rings[0];yz=v[loop,1:];area=np.sum(yz[:,0]*np.roll(yz[:,1],-1)-yz[:,1]*np.roll(yz[:,0],-1))/2
    assert area>0,area
    caps=loop[mf.triangulate([yz],1.e-6,False)]
    fv=np.vstack([f,caps])
    tip=mf.Manifold(mf.Mesh(np.asarray(v,'f'),np.asarray(fv,'uint32')))
    if tip.is_empty() or tip.status()!=mf.Error.NoError:raise ValueError(tip.status())
    outer=mf.CrossSection([yz])
    posterior=orig.trim_by_plane([1.,0,0],plane-.035)
    shell=posterior^prism(outer,plane-.04,55.)
    shaft=orig.trim_by_plane([1.,0,0],SEAT+.002)
    # All actual bearing material behind the original seat is retained. The upper
    # cap, where the seating surface varies in depth, is pulled from the source.
    stock=orig.trim_by_plane([0,0,1],CENTER+4.64)
    new=(tip+shell+shaft+stock).as_original().set_tolerance(.00005).simplify(.00012)
    total=new.transform(np.c_[B,off]).to_mesh()
    np.savez_compressed(dst,v=total.vert_properties[:,:3],f=total.tri_verts)
    print('volume',orig.volume(),new.volume(),'split',plane,'rings',len(loop),'faces',len(total.tri_verts))
if __name__=='__main__':generate(*map(Path,sys.argv[1:3]))
