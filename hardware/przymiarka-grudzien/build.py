from model import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepCheck import BRepCheck_Analyzer
from pathlib import Path
import sys

# Shared construction coordinates for native BRep and the original print meshes.
parts={
    'Podstawa':('E19_RearBase',[
        ('+', [68.75,-89.1,47.55],[72.14,-78.16,53]),
        ('+', [68.75,-89.1,52],[72.14,-88.15,55.5]),
        ('+', [68.75,-79.75,52],[72.14,-78.16,55.5]),
        ('+', [71.5,-87.8,50.8],[89,-80.1,53]),
        ('+', [85,-86,44.45],[88.5,-82,51.2])]),
    'Taca':('E19_RearLid',[('-', [176.3,45.35,161.6],[184.1,48,166])]),
    '24S_FrontServiceDeck':('E19_ForeLid',[
        ('+',[-3.4,-34.5,171.4],[5.6,-31.9,173]),
        ('-',[-11.6,-30.32,160],[14.6,-9.4,184])])}
wire='NIGHT_INLINE_RL_W044'
def brep(s):
    out=io.BytesIO()
    BRepTools.Write_s(s,out)
    return out.getvalue()

def output(name,m,shift):
    assert m.status()==md.Error.NoError and sum(p.volume()>0 for p in m.decompose())==1
    data=m.to_mesh64()
    b=tm.Trimesh(data.vert_properties[:,:3],data.tri_verts,process=False)
    if name=='Potylica':
        b.vertices=np.c_[186-b.vertices[:,2],b.vertices[:,1],b.vertices[:,0]+232.6710205078125]
    else:
        b.apply_translation(-shift)
    path=Path(name+'.stl')
    # Binary STL rounds coordinates to float32. Drop only collapsed faces.
    b.vertices=b.vertices.astype('<f4')
    b.update_faces(b.area_faces>0)
    path.write_bytes(b.export(file_type='stl'))
    test=tm.load(path)
    print(name,test.is_volume,test.body_count,test.volume,test.bounds)
    assert test.is_volume and test.body_count==(2 if name=="Podstawa" else 1) and max(test.extents+[16,16,8])<256

def body(name):
    key,ops=parts[name]
    s=shape(key)
    shift=bounds(s)[0]
    m=manifold(original(name).apply_translation(shift))
    print(name,'start',shift,volume(s),m.volume())
    # Form the connected support first to avoid five passes on the full base.
    pad=None
    for op,a,b in ops:
        if op=='+':
            pad=box(a,b) if pad is None else boolean(pad,box(a,b),BRepAlgoAPI_Fuse)
            m=m+block(a,b)
        else:
            if pad is not None:
                s=boolean(s,pad,BRepAlgoAPI_Fuse)
                pad=None
            s=boolean(s,box(a,b),BRepAlgoAPI_Cut)
            m=m-block(a,b)
    if pad is not None:
        s=boolean(s,pad,BRepAlgoAPI_Fuse)
    print(name,volume(s),m.volume())
    assert len(list(solids(s)))==1
    assert BRepCheck_Analyzer(s).IsValid()
    Path(key+'.brp').write_bytes(brep(s))
    output(name,m,shift)

def head():
    m=manifold(mesh(z)[0])-block([-151,-28,60],[-100,28,97])
    data=m.to_mesh()
    v=np.asarray(data.vert_properties[:,:3],dtype='<f4')
    f=np.asarray(data.tri_verts,dtype='<u4')
    a=np.empty((len(f),6),dtype='<u4')
    a[:,:3]=f
    # FreeCAD stores one adjacent facet per directed edge i -> (i+1)%3.
    u=f.ravel().astype(np.int64)
    w=np.roll(f,-1,axis=1).ravel().astype(np.int64)
    order=np.argsort(u*len(v)+w)
    rev=np.argsort(w*len(v)+u)
    assert np.array_equal(u[order],w[rev]) and np.array_equal(w[order],u[rev])
    neighbors=np.empty(len(u),dtype='<u4')
    neighbors[order]=rev//3
    a[:,3:]=neighbors.reshape(-1,3)
    raw=z.read('MeshKernel7.bms')[:264]+struct.pack('<II',len(v),len(f))
    Path('head.bms').write_bytes(raw+v.tobytes()+a.tobytes()+np.stack([v.min(0),v.max(0)],axis=1).tobytes())
    output('Potylica',m,None)

if __name__=='__main__':
    for name in sys.argv[1:] or [*parts,'Potylica']:
        if name=='Potylica':head()
        else:body(name)
