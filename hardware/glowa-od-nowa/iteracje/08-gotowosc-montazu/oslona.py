"""I8. World coordinates in millimetres. Each stock interface is constructed on the reopened I7 sleeve."""
from pathlib import Path
import sys,numpy as np,manifold3d as mf
from mesh_core import readmesh,clean,box,export,M
from neck_fit import Y


def ray(s,ang,z):
    v=np.r_[np.cos(np.deg2rad(ang)),np.sin(np.deg2rad(ang)),0.]
    origin=np.r_[Y[:2],z]
    return [round(float(np.dot(np.asarray(h.position)-origin,v)),2) for h in s.ray_cast(origin,origin+180*v)]

def sweep(a,b,section,step=1):
    angles=np.linspace(a,b,int(np.ceil((b-a)/step))+1)
    v=[];f=[]
    for angle in angles:
        profile=np.array(section(angle));r,z=profile.T;t=np.radians(angle)
        v.extend(np.c_[Y[0]+r*np.cos(t),Y[1]+r*np.sin(t),z])
    count=len(profile)
    for i in range(len(angles)-1):
        for j in range(count):
            k=(j+1)%count;a0=i*count+j;b0=i*count+k
            f.extend([[a0,a0+count,b0+count],[a0,b0+count,b0]])
    for j in range(1,count-1):f.extend([[0,j,j+1],[(len(angles)-1)*count,(len(angles)-1)*count+j+1,(len(angles)-1)*count+j]])
    s=clean(np.array(v),np.array(f))
    return s if s.volume()>0 else clean(np.array(v),np.array(f)[:,::-1])

def rise(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)
def sill(a):
    return 128.3+39.5*rise((a+27)/16)*rise((75-a)/19)
def build(base):
    m=readmesh(base/'Oslona_Yaw.npz')
    cut=sweep(-27,75,lambda t:[[59,120],[93,120],[93,sill(t)],[59,sill(t)]],.5)
    trimmed=m-cut
    # The local inside return follows the measured radial wall of the real part.
    zref=np.arange(130,174.01,.25);valid=[]
    for z in zref:
        hits=[r for r in ray(m,24,z) if 63<r<87]
        if len(hits)>=2:valid.append([z,hits[-2],hits[-1]])
    table=np.array(valid)
    def hem(t):
        h=sill(t);r=np.interp(h+1.4,table[:,0],table[:,1])
        return [[r-2.7,h+.18],[r+1.0,h+.18],[r+1.0,h+3.6],[r-1.4,h+2.4],[r-2.7,h+1.55]]
    rim=sweep(-24,71,hem,.5)
    # Limit the return to levels at which the sleeve is actually present.
    from mesh_core import box
    rim=rim^box([-200,-120,131.5],[-20,120,180])
    s=trimmed+rim
    components=s.decompose()
    if len(components)!=1:raise ValueError([p.volume() for p in components])
    return s

def recess(base,s):
 old=readmesh(base/'Oslona_Yaw.npz')
 table=[]
 for z in np.arange(138,174,.25):
  hit=[r for r in ray(old,24,z) if 63<r<87]
  if len(hit)>=2:table.append([z,hit[-2]])
 zz,rr=np.array(table).T
 def section(a):
  h=sill(a)+.5
  r=np.interp(h+.75,zz,rr)-.2
  # H19's upper head reaches radius 65.5 on the vertical draw.
  # The installed fuse ends at z=155.65; the microphone housing is outside the inner return.
  ri=66.75;bottom=162.05+.30*(1-rise(a/7)*rise((54.73-a)/7))
  shoulder=h-3.35
  return [[ri,bottom],[ri+2.35,bottom],[ri+2.35,shoulder-2.4],[r+.4,h-.8],[r+.4,h+1.8],[ri,shoulder+.6]]
 return s+sweep(.17,54.73,section,.5)


def channel(s):
 # Centreline of the long slot is at z=160.35; its flat sides span 14.1 mm.
 # End caps follow half ellipses in the unrolled wall. Overrun in radius is a tool, not material.
 def limits(a):
  shift=max(-59.-a,0.,a+13.)
  half=7.05*np.sqrt(max(.0001,1-(shift/5.7)**2))
  return 160.35-half,160.35+half
 def tool(a):
  lo,hi=limits(a);return [[68,lo],[87,lo],[87,hi],[68,hi]]
 cut=sweep(-64.69,-7.31,tool,.35)
 opened=s-cut
 # A broad coined lower edge carries the jackets. It returns inwards, retaining the original outer flank.
 # Only reinforce existing polymer: use the projection of the uncut wall on its inside.
 def lip(a):
  lo,_=limits(a); return [[73.0,lo-2.8],[79.4,lo-2.8],[79.4,lo],[75.0,lo],[73.0,lo-1.2]]
 rib=sweep(-58.,-16.,lip,.5)
 # Follow the actual local shell. Local material is thickened towards yaw axis by 2.8 mm.
 inside=s.translate(-Y).scale([.965,.965,1.]).translate(Y)
 rib=rib^inside
 return (opened+rib)-cut

def wall():
 # Straight cheeks and one tangent quarter-circle around the forward/outboard corner.
 R=4.15;cx,cy=-163.65,-42.57
 path=[(cx-R,y,-1.,0.)for y in np.linspace(-32.,cy,9,endpoint=False)]
 path += [(cx+R*np.cos(t),cy+R*np.sin(t),np.cos(t),np.sin(t)) for t in np.linspace(np.pi,1.5*np.pi,21)]
 path += [(x,cy-R,0.,-1.) for x in np.linspace(cx,-150.9,15)[1:]]
 groups=[]
 for x,y,nx,ny in path:
  u=np.clip((x+155.5)/4.25,0.,1.);top=113.7;bottom=103.65+6.8*u*u*(3-2*u)
  v=np.clip((-y-41.3)/2.45,0.,1.);w=np.clip((-x-160.15)/2.7,0.,1.);bottom+=8.45*(v*v*(3-2*v))*(w*w*(3-2*w))
  sec=[(-1.01,bottom+.4),(-.65,bottom),(.65,bottom),(1.01,bottom+.4),(1.01,top),(-1.01,top)]
  groups.append(M.hull_points(np.array([[x+v*nx+dy*ny,y+v*ny-dy*nx,z]for v,z in sec for dy in [-.035,.035]])))
 return M.batch_boolean([M.batch_hull([a,b])for a,b in zip(groups,groups[1:])],mf.OpType.Add)

def relieve(s):
 def section(a):
  cap=120.+17.4*rise((a+42.)/6.)*rise((-13.-a)/5.)
  return [[63.,102.],[90.,102.],[90.,cap],[63.,cap]]
 entry=sweep(-42.,-13.,section,.4)
 def harness(a):
  # Retain the lower mounting tongue. This common window passes the full fixed resistor above it.
  arch=135.+11.4*rise((a+59.)/5.)*rise((-4.-a)/5.)
  return [[71.5,133.3],[89.,133.3],[89.,arch],[71.5,arch]]
 return s-entry-sweep(-59.,-4.,harness,.4)

def run(base,work):
    work.mkdir(exist_ok=True,parents=True)
    # Use the same single-precision exchange as the artifact saved and reopened in FreeCAD.
    path=work/'Oslona_Yaw.stl'
    export(build(base),path)
    for op in (lambda s:recess(base,s),channel,lambda s:s+wall(),relieve):
        result=op(readmesh(path))
        if len(result.decompose())!=1:
            raise ValueError('Przerwane osadzenie osłony')
        export(result,path)
    # Collapse float32 boolean slivers below one micron before native serialization.
    export(readmesh(path).as_original().set_tolerance(.0005).simplify(.001),path)
    import trimesh
    import numpy as np
    from meshlib import mrmeshpy as mr, mrmeshnumpy as mn
    # Validate both native coordinates and the actual plate translation.
    for _ in range(3):
        export(readmesh(path).as_original().set_tolerance(.0005).simplify(.001),path)
        m=trimesh.load_mesh(path,process=True)
        v=m.vertices; f=m.faces.astype('i'); shift=np.r_[128-(v[:,:2].max(0)+v[:,:2].min(0))/2,-v[:,2].min()]
        if all(len(mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(f,(v+d).astype('f'))))==0 for d in (0.,shift)):
            m.export(path)
            return
    raise ValueError('Pozostały przecinające się trójkąty')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
