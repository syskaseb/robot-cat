"""One parabolic cranial dome and a pair of tapered pinnae. Dimensions in millimetres."""
from pathlib import Path
import numpy as np,sys,json
from scipy.ndimage import gaussian_filter1d
from mesh_core import contour
from mechanical import section_band
import manifold3d as mf

def ease(t):
    t=np.clip(t,0.,1.)
    return t**3*(10+t*(-15+6*t))

def mesh(v,f):
    return mf.Manifold(mf.Mesh(v.astype('f'),f.astype('uint32')))

def bezier(a,b,c,t):
    t=t[:,None];return (1-t)**2*a+2*(1-t)*t*b+t**2*c

JOINT=-201.; Z0=211.73; Z1=215.51; LEAN=-.60
def side_curve():
    seg=[([22.,251.],[37.,271.],[61.,284.6]),
         ([61.,284.6],[69.,290.0],[73.3,281.6]),
         ([73.3,281.6],[80.6,265.9],[82.4,246.]),
         ([82.4,246.],[84.,226.],[80.0,207.5]),
         ([80.,207.5],[58.,206.],[39.,219.]),
         ([39.,219.],[16.,235.],[22.,251.])]
    return np.vstack([bezier(*map(np.array,g),np.linspace(0,1,55,endpoint=False)) for g in seg])
def distances(y,z):
    poly=side_curve();dd=np.full(y.shape,np.inf);edge=np.full(y.shape,np.inf);inside=np.zeros(y.shape,dtype=bool)
    for k,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
        e=b-a;t=np.clip(((y-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1)
        d=(y-a[0]-t*e[0])**2+(z-a[1]-t*e[1])**2;dd=np.minimum(dd,d)
        if k<4*55:edge=np.minimum(edge,d)
        if abs(e[1])>1.e-10:inside^=((a[1]>z)!=(b[1]>z))&(y<a[0]+(z-a[1])*e[0]/e[1])
    return np.where(inside,1,-1)*np.sqrt(dd),np.sqrt(edge)
def shapes(x,y,z,od,ed):
    # Approximate signed distances in mm for a tangent union. The bowl extends
    # below the visible skull junction, so the dome itself closes its bottom.
    dx=x+193.;ky=.00755;kx=.01155+.0009/(1+np.exp(np.clip(dx/8.,-30,30)))
    dome=(263.7-z-kx*dx**2-ky*y**2)/np.sqrt(1+(2*kx*dx)**2+(2*ky*y)**2)
    mid=-194.1+.60*(y-62.)-.215*(z-264.)
    radius=8.55+.035*(267.-z)
    cup=8.25*(1.-np.exp(-(np.maximum(ed-2.7,0.)/6.5)**2))
    center=mid+.5*cup;r=radius-.5*cup
    h=1.-np.exp(np.clip(-od/2.5,-22,5))
    ear=(h-((x-center)/r)**2)*r*.50
    # The 4.8 mm blend follows both shells round the base. Compact support
    # preserves the free rim and the forehead away from their contact.
    blend=np.maximum(0.,4.8-np.abs(dome-ear))
    return np.maximum(dome,ear)+blend**2/(4*4.8),dome,ear,cup
def low(v):
    x,y,z=v.astype(float).T;s=np.abs(y)
    # Affine lateral contraction outside the lands. Full screw bores and
    # the yaw-side return retain their coordinates.
    q=np.maximum(s-63.7,0.);q=np.where(q<3.,q*q/6.,q-1.5)
    k=(.125+.26*ease((194.-z)/45.))*ease((z-133.)/18.)
    wt=ease((x+247.)/35.)*ease((-153.-x)/32.)
    w=v.astype(float).copy();w[:,1]-=np.sign(y)*q*k*wt
    return w.astype('f')
def radial(bodies,z):
    ang=np.linspace(-np.pi,np.pi,720,endpoint=False)
    lines=[p for m in bodies for p in m.slice(float(z)).to_polygons()]
    edges=np.concatenate([np.stack((p,np.roll(p,-1,axis=0)),1) for p in lines])
    c=np.array([-195.,0.]);a,b=(edges-c).transpose(1,0,2);delta=b-a
    rr=[]
    for t in ang:
        d=np.array([np.cos(t),np.sin(t)]);w=a[:,0]*d[1]-a[:,1]*d[0];w2=b[:,0]*d[1]-b[:,1]*d[0]
        ids=(w*w2<=0)&(abs(w-w2)>1.e-9)
        p=a[ids]+(w[ids]/(w[ids]-w2[ids]))[:,None]*delta[ids];rr.append(np.max(p@d))
    return ang,gaussian_filter1d(rr,1.35,mode='wrap')
def make_upper(bodies,out):
    step=.65; origin=np.array([-280.43,-96.21,204.13])
    xv=np.arange(origin[0],-76,step);yv=np.arange(origin[1],97,step);zv=np.arange(origin[2],290.,step)
    y=yv[:,None];oldz=np.arange(206.,233.,1.5)
    profiles=np.array([radial(bodies,h)[1] for h in oldz]);ang=np.linspace(-np.pi,np.pi,720,endpoint=False)
    YY,ZZ=np.meshgrid(abs(yv),zv,indexing='ij');od,ed=distances(YY,ZZ)
    field=[]
    for i,z in enumerate(zv):
        x=xv[None,:]+LEAN*(z-Z0);new=shapes(x,abs(y),z,od[:,i,None],ed[:,i,None])[0]
        if z<232.:
            j=int(np.clip(np.searchsorted(oldz,z)-1,0,len(oldz)-2));t=np.clip((z-oldz[j])/1.5,0,1)
            radii=(1-t)*profiles[j]+t*profiles[j+1];theta=np.arctan2(y,x+195.)
            old=np.interp(theta,ang,radii,period=2*np.pi)-np.hypot(y,x+195.)
            u=ease((z-Z0)/(232.-Z0));new=old+(new-old)*u
        field.append(np.minimum(new,z-205.27))
    F=np.array(field,dtype='f')
    gz,gy,gx=np.gradient(F,step)
    # Gradient in the true assembly frame corrects cavity thickness for the
    # sloping seam coordinates.
    depth=F/np.maximum(np.sqrt(gx*gx+gy*gy+(gz-LEAN*gx)**2),.2)
    def iso(f):return contour(np.ascontiguousarray(f,dtype='f'),origin,step,level=.017,reduce=.43)
    outer=iso(F)
    # Distance to air limits the hollow near the free tip and the narrow lip.
    from scipy.ndimage import distance_transform_edt
    depth=np.minimum(depth,distance_transform_edt(F>0)*step*.77)
    cavity=iso(depth-2.85)
    skin=outer-cavity
    front=skin.trim_by_plane([-1,0,0],-JOINT+.14)
    rear=skin.trim_by_plane([1,0,0],JOINT+.14)
    rim=section_band(outer,JOINT,JOINT-2.65,JOINT-.14,.9,6.25)
    tongue=section_band(outer,JOINT,JOINT-1.2,JOINT+2.6,3.85,5.95)
    clearance=section_band(outer,JOINT,JOINT+.10,JOINT+3.15,3.53,7.2)
    transform=[[1.,0.,LEAN,-LEAN*Z0],[0.,1.,0.,0.],[0.,0.,1.,0.]]
    for n,m in [('Maska',front+rim+tongue),('Potylica',rear-clearance)]:
        m=m.transform(transform);a=m.to_mesh();np.savez_compressed(out/(n+'-gora.npz'),v=a.vert_properties[:,:3],f=a.tri_verts)
        print(n,m.status(),len(a.tri_verts),flush=True)
def generate(base,out):
    out.mkdir(exist_ok=True,parents=True);bodies=[]
    for n in ('Maska','Potylica'):
        a=np.load(base/(n+'.npz'));v=low(a['v']);bodies.append(mesh(v,a['f']))
        np.savez_compressed(out/(n+'-dol.npz'),v=v,f=a['f'])
    make_upper(bodies,out)
if __name__=='__main__':generate(*map(Path,sys.argv[1:3]))
