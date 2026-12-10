import io,zipfile,subprocess,xml.etree.ElementTree as ET
import numpy as np,trimesh as tm, manifold3d as md
from scipy.spatial.transform import Rotation
from OCP.BRep import BRep_Builder
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Trsf
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common,BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
import struct

root='hardware/print-package-2026-11-25/'


def read(path):
    return subprocess.check_output(['git','show','e25c4b34:'+path])
z=zipfile.ZipFile(io.BytesIO(read(root+'s0-keyless/ogon-czlonowy/Mruczek-ogon-czlonowy.FCStd')))
doc=ET.fromstring(z.read('Document.xml'))
objects={o.get('name'):o for o in doc.find('ObjectData')}


def prop(o,k):
    return o.find(f"./Properties/Property[@name='{k}']")[0]


def shape(k,archive=z):
    o=objects[k] if archive is z else ET.fromstring(archive.read("Document.xml")).find(f"./ObjectData/Object[@name='{k}']")
    p=prop(o,'Placement').attrib
    t=gp_Trsf()
    t.SetValues(*np.c_[Rotation.from_quat([float(p['Q'+i]) for i in '0123']).as_matrix(),[float(p['P'+i]) for i in 'xyz']].ravel())
    s=TopoDS_Shape()
    BRepTools.Read_s(s,io.BytesIO(archive.read(prop(o,'Shape').get('file'))),BRep_Builder())
    return s.Located(TopLoc_Location(t))


def bounds(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s,b,False,False)
    return np.array([b.CornerMin().Coord(),b.CornerMax().Coord()]).reshape(2,3)


def solids(s):
    e=TopExp_Explorer(s,TopAbs_SOLID)
    while e.More():
        yield e.Current()
        e.Next()


def box(a,b):
    return BRepPrimAPI_MakeBox(gp_Pnt(*a),gp_Pnt(*b)).Shape()


def volume(s):
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,g)
    return g.Mass()


def boolean(a,b,op=BRepAlgoAPI_Common):
    tool=op(a,b)
    assert tool.IsDone()
    return tool.Shape()


def mesh(archive,k='Potylica'):
    o=objects[k]
    raw=archive.read(prop(o,'Mesh').get('file'))
    n,f=struct.unpack_from('<II',raw,264)
    v=np.frombuffer(raw,'<f4',3*n,272).reshape(-1,3)
    a=np.frombuffer(raw,'<u4',6*f,272+12*n).reshape(-1,6)
    p=prop(o,'Placement').attrib
    rotation=Rotation.from_quat([float(p['Q'+i]) for i in '0123'])
    vertices=rotation.apply(v)+[float(p['P'+i]) for i in 'xyz']
    return tm.Trimesh(vertices,a[:,:3],process=False),a


def localmesh(k):
    return mesh(z,k)[0]


def manifold(m):
    return md.Manifold(md.Mesh64(np.array(m.vertices),np.array(m.faces,dtype=np.uint64)))


def block(a,b):
    return md.Manifold.cube(np.subtract(b,a)).translate(a)


def original(name):
    path=root+('STL/' if name.startswith('24') else 's0-keyless/naroza-zadu/STL/')+name+'.stl'
    return tm.load(io.BytesIO(read(path)),file_type='stl')
