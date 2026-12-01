"""Native XY sections above the crown, and nearest actual faces in the camera-side view."""
from pathlib import Path
import numpy as np,sys,json,zipfile
from loft import mesh

def section(native,folder):
    with zipfile.ZipFile(native) as archive:
        parts=[]
        for n in ('Maska','Potylica'):
            a=np.load(folder/(n+'.npz'));v,f=a['v'],a['f']
            cols=np.frombuffer(archive.read('I10_'+n+'_kolor'),offset=4,dtype='u1').reshape(-1,4)
            assert len(cols)==len(f)
            parts.append((v,f,cols,mesh(v,f)))
    allv=np.concatenate([v for v,_,_,_ in parts])
    crown=allv[abs(allv[:,1])<2,2].max();tip=allv[:,2].max()
    rows=[]
    for side in (-1,1):
        for level in (.25,.5,.75):
            z=float(crown+(tip-crown)*level)
            loops=[np.asarray(q) for _,_,_,m in parts for q in m.slice(z).to_polygons() if np.mean(q[:,1])*side>0]
            def area(p):
                return np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])/2
            p=max(loops,key=lambda s:abs(area(s)));lo,hi=p[:,1].min(),p[:,1].max()
            distances=[];xs=[]
            for y in np.linspace(lo+.6,hi-.6,65):
                hits=sorted((r.position[0],r,m) for _,_,_,m in parts for r in m.ray_cast([-290,y,z],[-90,y,z]))
                if not hits:continue
                _,r,m=hits[0];xs.append([float(y),float(r.position[0])])
                if len(hits)>=4:
                    origin=np.array(r.position);norm=np.array(r.normal)
                    h=m.ray_cast(origin-.003*norm,origin-35*norm)
                    if h:distances.append(float(np.linalg.norm(h[0].position-origin)))
            xs=np.array(xs);baseline=np.interp(xs[:,0],xs[[0,-1],0],xs[[0,-1],1])
            rows.append(dict(strona=side,od_korony=level,Z=z,szerokosc_Y=float(np.ptp(p[:,1])),glebokosc_X=float(np.ptp(p[:,0])),obwod_zew=float(np.linalg.norm(p-np.roll(p,1,axis=0),axis=1).sum()),pole_zew=abs(area(p)),pole_materialu=sum(area(q) for q in loops),wglebienie_od_cieciwy_X=float(max(xs[:,1]-baseline)),liczba_promieni_sciany=len(distances),min_sciany_po_normalnej=min(distances,default=None)))
    direction=np.array([-.8,.58,.155]);direction/=np.linalg.norm(direction)
    right=np.cross([0,0,1],direction);right/=np.linalg.norm(right);up=np.cross(direction,right);scale=740/260
    cuts={}
    for rel in (.98,1.02,1.05,1.08):
        row=442-rel*178;pixels=np.arange(0,380);depth=np.full(380,-np.inf);dish=np.zeros(380,bool)
        for v,f,col,m in parts:
            xyz=v.astype(float)-[-228.,0.,209.]
            pts=np.column_stack([380+scale*(xyz@right),370-scale*(xyz@up),xyz@direction])
            tri=pts[f];ids=np.flatnonzero((tri[:,:,1].min(1)<=row)&(tri[:,:,1].max(1)>row))
            for i in ids:
                a=tri[i];b=np.roll(a,-1,axis=0);k=(a[:,1]>row)!=(b[:,1]>row)
                p=a[k]+((row-a[k,1])/(b[k,1]-a[k,1]))[:,None]*(b[k]-a[k]);p=p[np.argsort(p[:,0])]
                if len(p)!=2 or p[1,0]-p[0,0]<1.e-9:continue
                ix=pixels[(pixels>=p[0,0])&(pixels<=p[1,0])]
                d=np.interp(ix,p[:,0],p[:,2]);hit=d>depth[ix];depth[ix[hit]]=d[hit];dish[ix[hit]]=not np.array_equal(col[i],[255,53,52,51])
        outer=np.flatnonzero(np.isfinite(depth));inner=np.flatnonzero(dish)
        if len(outer) and len(inner):
            cuts[str(rel)]=dict(row=row,obrys=int(outer[0]),wneka=int(inner[0]),pas_px=int(inner[0]-outer[0]),pas_E=(inner[0]-outer[0])/178)
    volumes=[m.trim_by_plane([0,0,1],float(crown)).volume() for _,_,_,m in parts]
    return dict(korona_Z=float(crown),czubek_Z=float(tip),material_obu_uszu_nad_korona_mm3=sum(volumes),stacje=rows,pas_w_skosie=cuts)

if __name__=='__main__':
    native,folder,out=map(Path,sys.argv[1:]);out.write_text(json.dumps(section(native,folder),indent=1),encoding='utf8')
