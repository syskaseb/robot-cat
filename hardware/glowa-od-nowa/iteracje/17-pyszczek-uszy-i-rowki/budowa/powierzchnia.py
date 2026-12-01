"""Ruled radial sections join the real press-in nose contour to the broad upper pads.
Sections are defined in the physical insertion frame; the latch shoulder stays behind the edit.
"""
from pathlib import Path
import numpy as np,sys,json,shutil
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from obwod import B,off,charts,CENTER
from geometria import ease
def run(base,out):
    out.mkdir(parents=True,exist_ok=True)
    mask,nose,radius,xat=charts(base)
    angle=np.linspace(-np.pi,np.pi,241)[:-1];dd=np.linspace(.7,17.,83)
    h=np.array([[xat(mask,t,radius(t)+d) for d in dd] for t in angle])
    start=np.array([xat(nose,t,radius(t)-.075) for t in angle])+.48
    for i in range(len(h)):
        good=(h[i]<-242)&np.isfinite(h[i])
        if not np.any(good):raise ValueError(angle[i])
        h[i]=np.interp(dd,dd[good],h[i,good])
    # Small angular filtering removes facet-scale variation at the edge.
    start=gaussian_filter1d(start,1.35,mode='wrap')
    raw=h.copy();h=gaussian_filter1d(h,1.2,axis=0,mode='wrap')
    span=12.8-4.1*ease((np.sin(angle)-.10)/.52)
    goals=[];correction=[]
    for i,dend in enumerate(span):
        end=np.interp(dend,dd,h[i])
        slope=(np.interp(dend+1.,dd,h[i])-np.interp(dend-1.,dd,h[i]))/2.
        sec=(end-start[i])/dend
        # Do not extrapolate a hidden eye bay as the contact slope.
        slope=np.clip(slope,-1.7,2.4)
        t=np.clip(dd/dend,0,1)
        # One Hermite span from the nose edge to the cheek. The entry
        # tangent follows the mean radial transition at the aperture.
        goal=(2*t**3-3*t**2+1)*start[i]+(t**3-2*t**2+t)*dend*.80*sec+(-2*t**3+3*t**2)*end+(t**3-t**2)*dend*slope
        goals.append(goal)
        depth=np.maximum(h[i]-goal,0)
        correction.append(depth*ease((dend+1.5-dd)/3.2))
    correction=np.array(correction)
    correction=gaussian_filter1d(correction,.85,axis=0,mode='wrap')
    def lut(values,t,d):
        return RegularGridInterpolator((np.r_[angle,np.pi],dd),np.vstack([values,values[0]]))(np.c_[t,d.clip(dd[0],dd[-1])])
    a=np.load(base/'Maska.npz');v=a['v'].astype(float);f=a['f']
    local=(v-off)@B;x,y,z=local.T
    t=np.arctan2(z-CENTER,y);rs=np.hypot(y,z-CENTER);d=rs-radius(t)
    old=lut(h,t,d)
    # The physical front can be extended along its bore. The downstream
    # bearing and the complete insertion envelope remain free.
    w=ease((d+.03)/.29)*ease((16.-d)/2.)*ease((old+7.-x)/5.)
    w*=ease((np.sin(t)+1.03)/.35)
    from stok import SEAT
    # The previous upper load land spans the aperture as a single face.
    # Pin all its vertices and blend away *on the shell*, so an exterior
    # cheek at the same X remains free to reach the side of the nose.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    lengths=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)
    graph=coo_matrix((lengths,(edges[:,0],edges[:,1])),shape=(len(v),len(v))).tocsr()
    centra=local[f].mean(axis=1);ang=np.arctan2(centra[:,2]-CENTER,centra[:,1])
    radial=np.hypot(centra[:,1],centra[:,2]-CENTER)-radius(ang)
    seat=((abs(x[f]-(SEAT+.14)).max(1)<.20)&(radial<5.)) | ((radial<.28)&(centra[:,0]>SEAT-1.6))
    protected=np.unique(f[seat]);distance=dijkstra(graph,directed=False,indices=protected,min_only=True,limit=5.)
    w*=ease(distance/3.3)
    shift=w*lut(correction,t,d)
    u=v-shift[:,None]*B[:,0]
    np.savez_compressed(out/'Maska.npz',v=u.astype('f'),f=f)
    for n in ('Maska-rgba.npy','Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz'):shutil.copyfile(base/n,out/n)
    print('Added external depth',shift.max(),'mm;',sum(shift>.05),'vertices',flush=True)
    report=dict(max_mm=shift.max(),sections={})
    newmask,_,_,_=charts(out)
    for deg in [-40,-20,0,10,20,40,65,90]:
        th=np.radians(deg);ds=[.75,1,2,3,4,5,7,9,11]
        report['sections'][str(deg)]=dict(delta_r_mm=ds,x_before_mm=[xat(mask,th,radius(th)+d) for d in ds],x_after_mm=[xat(newmask,th,radius(th)+d) for d in ds])
    (out.parent/'profil-przy-nosie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
