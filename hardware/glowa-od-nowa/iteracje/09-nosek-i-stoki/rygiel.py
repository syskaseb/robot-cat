"""Exact translational sweep of the actual keeper, including the stop on its handle."""
import numpy as np
import manifold3d as mf
from mesh_core import M
from stok import TO_LOCAL

def swept(pin,begin,end):
    """Moving-solid boundary equals the end poses plus prisms swept by its faces."""
    raw=pin.to_mesh()
    triangles=raw.vert_properties[:,:3][raw.tri_verts].astype(float)
    delta=np.array(end)-begin
    areas=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    cells=[pin.translate(begin),pin.translate(end)]
    for tri in triangles[areas@delta>1.e-8]:
        cells.append(M.hull_points(np.vstack([tri+begin,tri+end])))
    return M.batch_boolean(cells,mf.OpType.Add)

def route(parts):
    pin=parts['Rygiel_nosa'].transform(TO_LOCAL)
    obstacles={n:s.transform(TO_LOCAL) for n,s in parts.items() if n in ('Maska','Nos','Oko_ToF','Oko_Cam')}
    out={}
    for label,begin,end in [('wysun_16_mm_w_bok',[0,0,0],[0,16,0]),('wyjmij_tylem_92_mm',[0,16,0],[92,16,0]),
                            ('kontrola_zbyt_dlugiego_ruchu_w_bok',[0,0,0],[0,24,0])]:
        solid=swept(pin,begin,end)
        out[label]={n:(solid^o).volume() for n,o in obstacles.items()}
    end=pin.translate([92,16,0])
    out['wyjscie_za_maske_w_osi_X_mm']=end.bounding_box()[0]-obstacles['Maska'].bounding_box()[3]
    return out
