"""Independent medial pinna rails, attached by a compact tangent union to the original dome."""
from pathlib import Path
import numpy as np,sys
# Use exact source curves and shell split of the accepted C edition.
from geometria import ease
from mesh_core import contour
import manifold3d as mf
from mechanical import section_band
import loft

def pinna_x(x,s,z,od,ed):
    j=-201.-.60*(z-211.73)
    mid=-194.1+.60*(s-62.)-.215*(z-264.)
    radius=8.55+.035*(267.-z)
    cup=8.25*(1.-np.exp(-(np.maximum(ed-2.7,0.)/6.5)**2))
    pivot=mid-radius*(1.-np.exp(-(np.maximum(od,0.)/2.1)**2))+cup
    factor=.52+.055*ease(ed/8.)
    w=ease((z-263.7+.00755*s*s+12.)/17.)*ease((s-22.)/18.)*ease((x-j-4.5)/15.)
    a=x+w*((1-factor)*(pivot-x)-.17*(s-67.))
    weight=ease((s-18)/28)*ease((z-200.)/35.)
    delta=.31*(z-276.)-.25*(s-67.)
    def vel(p):return weight*delta*ease((p-j-4.)/23.)*ease((-119.-p)/33.)
    for _ in range(5):
        h=.2;k1=vel(a);k2=vel(a+.5*h*k1);k3=vel(a+.5*h*k2);k4=vel(a+h*k3)
        a+=h*(k1+2*k2+2*k3+k4)/6
    return a
def rail(s,z):
    t=np.clip((67.0-s)/42.27,0.,1.24)
    return 32.*(.78*t+.22*t*t)*ease((z-213.)/23.)
def surfaces(x,y,z,od,ed):
    dx=x+193.;ky=.00755;kx=.01155+.0009/(1+np.exp(np.clip(dx/8.,-30,30)))
    dome=(263.7-z-kx*dx**2-ky*y**2)/np.sqrt(1+(2*kx*dx)**2+(2*ky*y)**2)
    mid=-194.1+.60*(y-62.)-.215*(z-264.)
    radius=8.55+.035*(267.-z)
    cup=8.25*(1.-np.exp(-(np.maximum(ed-2.7,0.)/6.5)**2))
    h=1.-np.exp(np.clip(-od/2.5,-22,5));center=mid+.5*cup;r=radius-.5*cup
    # Carry the actual front and back pinna (including the verified outer
    # rake and thin section) independently of the unwarped dome.
    root=np.sqrt(np.maximum(h,.012));forward=pinna_x(center-r*root,y,z,od,ed)
    aft=pinna_x(center+r*root,y,z,od,ed)
    hc=.5*(forward+aft)+rail(y,z);hr=.5*(aft-forward)/root
    ear=(h-((x-hc)/hr)**2)*hr*.50
    blend=np.maximum(0.,4.8-np.abs(dome-ear))
    return np.maximum(dome,ear)+blend**2/(4*4.8),dome,ear,cup
def upper(old,out):
    step=.65; origin=np.array([-280.43,-96.21,204.13])
    xv=np.arange(origin[0],-76,step);yv=np.arange(origin[1],97,step);zv=np.arange(origin[2],290.,step)
    y=yv[:,None];oldz=np.arange(206.,233.,1.5)
    profiles=np.array([loft.radial(old,h)[1] for h in oldz]);ang=np.linspace(-np.pi,np.pi,720,endpoint=False)
    YY,ZZ=np.meshgrid(abs(yv),zv,indexing='ij');od,ed=loft.distances(YY,ZZ)
    field=[];wall=[]
    for i,z in enumerate(zv):
        x=xv[None,:]+loft.LEAN*(z-loft.Z0)
        new,dome,ear,_=surfaces(x,abs(y),z,od[:,i,None],ed[:,i,None])
        if z<232.:
            j=int(np.clip(np.searchsorted(oldz,z)-1,0,len(oldz)-2));t=np.clip((z-oldz[j])/1.5,0,1)
            radii=(1-t)*profiles[j]+t*profiles[j+1];theta=np.arctan2(y,x+195.)
            saved=np.interp(theta,ang,radii,period=2*np.pi)-np.hypot(y,x+195.)
            u=ease((z-loft.Z0)/(232.-loft.Z0));new=saved+(new-saved)*u
        field.append(np.minimum(new,z-205.27))
        wall.append(2.85-.93*ease((ear-dome+1.)/8.)*ease((z-221.)/18.))
    F=np.array(field,dtype='f');gz,gy,gx=np.gradient(F,step)
    depth=F/np.maximum(np.sqrt(gx*gx+gy*gy+(gz-loft.LEAN*gx)**2),.2)
    def iso(f):return contour(np.ascontiguousarray(f,dtype='f'),origin,step,level=.017,reduce=.43)
    outer=iso(F)
    from scipy.ndimage import distance_transform_edt
    depth=np.minimum(depth,distance_transform_edt(F>0)*step*.77)
    from izopowierzchnia import cavity
    skin=outer-cavity(depth-np.array(wall,dtype='f'),origin,step);j=loft.JOINT
    front=skin.trim_by_plane([-1,0,0],-j+.14);rear=skin.trim_by_plane([1,0,0],j+.14)
    rim=section_band(outer,j,j-2.65,j-.14,.9,6.25)
    tongue=section_band(outer,j,j-1.2,j+2.6,3.85,5.95)
    clearance=section_band(outer,j,j+.10,j+3.15,3.53,7.2)
    transform=[[1.,0.,loft.LEAN,-loft.LEAN*loft.Z0],[0.,1.,0.,0.],[0.,0.,1.,0.]]
    for n,m in [('Maska',front+rim+tongue),('Potylica',rear-clearance)]:
        m=m.transform(transform);a=m.to_mesh();np.savez_compressed(out/(n+'-gora.npz'),v=a.vert_properties[:,:3],f=a.tri_verts)
        print(n,m.status(),len(a.tri_verts),flush=True)
def build(base,work):
    work.mkdir(parents=True,exist_ok=True);bodies=[]
    for n in ('Maska','Potylica'):
        a=np.load(base/(n+'.npz'));v=loft.low(a['v']);bodies.append(loft.mesh(v,a['f']))
        np.savez_compressed(work/(n+'-dol.npz'),v=v,f=a['f'])
    upper(bodies,work)
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
