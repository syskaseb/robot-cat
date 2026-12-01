"""Small upper socket return with a smooth entry and its original retainer land.
All sections are in the removable nose's insertion frame. Only the exposed
front return is filled. A shared seat depth keeps the rear bearing untouched.
"""
from pathlib import Path
import numpy as np,sys,json,shutil
import manifold3d as mf
from scipy.ndimage import gaussian_filter1d
from obwod import B,off,BACK,CENTER,charts
from geometria import ease
from stok import SEAT
from mesh_core import readmesh
from pary_siatki import pairs

def band(loops):
    rows,cols,dims=loops.shape
    v=loops.reshape(-1,3)
    f=[]
    for j in range(rows-1):
        a=np.arange(cols)+j*cols;b=np.roll(a,-1)
        f.extend(np.concatenate([np.c_[a,b,b+cols],np.c_[a,b+cols,a+cols]]))
    # Cross sections have two matched radial rows, stitched as an open sector.
    k=cols//2
    for end,rev in ((0,True),((rows-1)*cols,False)):
        for i in range(k-1):
            a=end+i;b=a+1;c=end+cols-2-i;d=c+1
            g=[(a,b,c),(a,c,d)]
            f.extend([t[::-1] for t in g] if rev else g)
    f=np.array(f,dtype='uint32')
    m=mf.Manifold(mf.Mesh(v.astype('f'),f))
    assert m.status()==mf.Error.NoError
    if m.volume()<0:m=mf.Manifold(mf.Mesh(v.astype('f'),f[:,::-1].copy()))
    return m

def run(base,out):
    out.mkdir(exist_ok=True,parents=True)
    mask,nose,r,xat=charts(base)
    ang=np.radians(np.linspace(9.,171.,217));shift=np.array([0,.09,.19,.33,.52,.78,1.10,1.5,2,2.7,3.55,4.55,5.75,7.,8.3])
    raw=[];start=[]
    for t in ang:
        rr=float(r(t));clear=.025*rr+.025
        st=[xat(mask,t,rr+clear+max(d,.52)) for d in shift]
        raw.append(st);start.append(xat(nose,t,rr-.06)+.35)
    raw=np.array(raw)
    for i,arr in enumerate(raw):
        ok=(arr<-242)&np.isfinite(arr)
        raw[i]=np.interp(shift,shift[ok],arr[ok])
    filtered=gaussian_filter1d(raw,2.1,axis=0,mode='nearest')
    start=gaussian_filter1d(np.array(start),2.,mode='nearest')
    loops=[];trace=[]
    for i,t in enumerate(ang):
        rr=float(r(t));clear=.025*rr+.025
        end=np.interp(6.7,shift,filtered[i])
        slope=(np.interp(7.7,shift,filtered[i])-np.interp(5.7,shift,filtered[i]))/2
        q=np.clip(shift/6.7,0.,1.);sec=(end-start[i])/6.7
        target=(2*q**3-3*q*q+1)*start[i]+(q**3-2*q*q+q)*6.7*.66*sec+(-2*q**3+3*q*q)*end+(q**3-q*q)*6.7*slope
        target+=.25*np.exp(-shift/.16)
        # Withdraw the cap's ends into existing skin over an arc length of 2.4 mm.
        t_weight=ease((t-ang[0])/.24)*ease((ang[-1]-t)/.24)
        w=t_weight*ease((8.30-shift)/2.5)
        front=raw[i]+.35+w*(target-raw[i]-.35)
        back=np.maximum(front+.42,raw[i]+1.50)
        # At the mouth there is no stock behind the front of the bearing plane.
        limit=SEAT-.65+24*ease((shift-.5)/3.)
        back=np.minimum(back,limit);front=np.minimum(front,back-.28)
        rad=rr+clear+shift
        y=np.cos(t)*rad;z=CENTER+np.sin(t)*rad
        front_xyz=np.c_[front,y,z];back_xyz=np.c_[back,y,z]
        loops.append(np.vstack([front_xyz,back_xyz[::-1]]))
        trace.append([float(np.degrees(t)),rr,clear,front[0],back[0]])
    fill=band(np.array(loops))
    # Transform the small tool rather than transforming the complete donor mesh.
    original=readmesh(base/'Maska.npz');tool=fill.transform(np.c_[B,off]);result=original+tool
    bodies=sorted(result.decompose(),key=lambda m:abs(m.volume()),reverse=True)
    print('components',[(m.num_tri(),round(m.volume(),5)) for m in bodies[:6]],flush=True)
    assert len(bodies)==1
    m=bodies[0];mesh=m.to_mesh();v0=mesh.vert_properties[:,:3];f0=mesh.tri_verts
    v,idx=np.unique(v0,axis=0,return_inverse=True);f=idx[f0];f=f[(f!=np.roll(f,1,axis=1)).all(1)].astype('i')
    np.savez_compressed(out/'Maska.npz',v=v,f=f)
    np.save(out/'Maska-rgba.npy',np.tile(np.array([255,53,52,51],dtype=np.uint8),(len(f),1)))
    for n in ('Potylica.npz','Potylica-rgba.npy','Nos.npz','Rygiel_nosa.npz','Oko_Cam.npz','Oko_ToF.npz'):shutil.copyfile(base/n,out/n)
    report=dict(dodano_mm3=m.volume()-original.volume(),samoprzeciecia=pairs(v,f),sekcje=trace[::12])
    print('fill',report['dodano_mm3'],'pairs',len(report['samoprzeciecia']),flush=True)
    (out.parent/'gorny-brzeg.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
