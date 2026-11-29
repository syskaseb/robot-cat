"""Horizontal sections of the exposed pinnae. All distances in assembly XYZ millimetres."""
from pathlib import Path
import sys,json,numpy as np
from pomiar import solid
def polygon(mesh,z,sign):
    rings=[np.array(q) for q in mesh.slice(z).to_polygons()]
    rings=[q for q in rings if np.all(sign*q[:,1]>0)]
    return max(rings,key=lambda p:np.ptp(p[:,1]))
def run(folder,reference,out):
    m=solid(folder/'Potylica.npz')
    mm_px=218*260/740/21
    base=189.675+(39-24.5)*mm_px
    tip=float(np.load(folder/'Potylica.npz')['v'][:,2].max())
    obj={'Z_nasady_z_kotwy_I2':base,'Z_czubka':tip,'przekroje':[]}
    for side in [-1,1]:
        for h in [.25,.5,.75]:
            z=(1-h)*base+h*tip
            q=polygon(m,z,side);a,b=np.sort(side*q[:,1])[[0,-1]]
            ys=np.linspace(a+.05,b-.05,201)
            xs=[];walls=[];back=[]
            for y in ys:
                hits=m.ray_cast([-350.,side*y,z],[-90.,side*y,z])
                xs.append(hits[0].position[0]);back.append(hits[-1].position[0]);walls.append(hits[1].position[0]-hits[0].position[0])
            x=np.array(xs);k=np.argmin(x[:100]);j=101+np.argmin(x[101:])
            chord=np.interp(ys[k:j+1],ys[[k,j]],x[[k,j]])
            dep=x[k:j+1]-chord;peak=k+dep.argmax()
            obj['przekroje'].append(dict(strona_Y=side,ulamek=h,Z=z,skrajne_absY=[a,b],szerokosc=b-a,obwiednia_X=np.ptp(q[:,0]),grubosc_X_w_srodku=back[100]-x[100],scianka_przednia_X_w_srodku=walls[100],wglebienie_za_cieciwa=float(dep.max()),odstep_grzbietow=ys[j]-ys[k],ramiona_od_krawedzi_do_grzbietu=[ys[k]-a,b-ys[j]],absY_max_wglebienia=ys[peak],obrys_XY=q.tolist()))
    rows=np.array([9,10,12,14,16,18])
    cols=[]
    for v in rows:
        z=189.675+(39-v)*mm_px
        q=polygon(m,z,1);l=polygon(m,z,-1)
        cols.append([(q[:,1].max()-l[:,1].min())/mm_px,(q[:,1].min()-l[:,1].max())/mm_px])
    refs=json.loads(reference.read_text(encoding='utf8'))['Ola']['front_przekroje_szerokosc_przerwa_px']
    sets={'CAD':cols,'Ola':[refs[str(v)] for v in rows]}
    obj['rzedy_front']=rows.tolist()
    obj['front_szerokosc_przerwa_px']=sets
    obj['katy_front_od_pionu_zew_wew']={n:np.degrees(np.arctan(np.abs(np.polyfit(rows,np.array(c)/2,1)[0]))).tolist() for n,c in sets.items()}
    obj['katy_profil_do_pionu_przod_tyl_os']={}
    for s in [-1,1]:
        p=[r for r in obj['przekroje'] if r['strona_Y']==s]
        xa=np.array([[np.min(np.array(r['obrys_XY'])[:,0]),np.max(np.array(r['obrys_XY'])[:,0])] for r in p])
        slopes=np.polyfit([r['Z'] for r in p],xa,1)[0]
        obj['katy_profil_do_pionu_przod_tyl_os'][s]=np.degrees(np.arctan(-np.r_[slopes,slopes.mean()])).tolist()
    out.write_text(json.dumps(obj,indent=1),encoding='utf8')
    print([[round(r[k],2) for k in ['Z','szerokosc','obwiednia_X','wglebienie_za_cieciwa']] for r in obj['przekroje'][:3]],obj['katy_front_od_pionu_zew_wew'])
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
