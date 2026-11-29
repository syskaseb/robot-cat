"""Match the page-six camera to the existing eye/nose registration; label actual solids along rays."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image
from mesh_core import readmesh
from pomiar_cienia import OFFSET,SCALE,shadow
from obrys import run as read_outline

def unit(v):return np.asarray(v)/np.linalg.norm(v)
D=unit([-.80,-.58,.155]);H=unit(np.cross([0,0,1],D));U=np.cross(D,H)
CENTER=np.array([-228.,0.,209.]);PIX=740/260
def pixel(v):return ((v-CENTER)@np.stack([H,-U]).T*PIX+[380,370])*SCALE+OFFSET

def silhouette(v,f,x):
    edges=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    p=pixel(v);a,b=edges.T;take=(p[a,0]>x)!=(p[b,0]>x)
    a,b=a[take],b[take];t=(x-p[a,0])/(p[b,0]-p[a,0])
    iy=p[a,1]+t*(p[b,1]-p[a,1]);i=np.argmax(iy)
    return float(iy[i]),(v[a[i]]+t[i]*(v[b[i]]-v[a[i]])).tolist()

def section(mask,nose,z):
    sub=[]
    for y in (0.,-7.,7.,-12.,12.):
        hit=mask.ray_cast([-370,y,z],[-225,y,z])
        if not hit:return None
        sub.append(np.array(hit[0].position))
    p=sub[0];view=sorted((np.linalg.norm(h.position-p),name) for mesh,name in [(mask,'Maska'),(nose,'Nos')] for h in mesh.ray_cast(p+140*D,p-.1*D) if np.dot(h.position-p,D)>-.04)
    # Largest distance from the point toward the camera is the first visible surface.
    occ=max(view,default=(0.,'Maska'))
    return dict(Z=z,X0=p[0],cofniecie_od_Y7=p[0]-.5*(sub[1][0]+sub[2][0]),cofniecie_od_Y12=p[0]-.5*(sub[3][0]+sub[4][0]),xy_planszy=pixel(p).tolist(),przesloniecie_mm=float(occ[0]),najblizsza_czesc=occ[1])

def measurements(pkg,old,new,views,baseviews):
    data={'obrys':read_outline(pkg/'referencja/oryginal-plansza.png',baseviews,views),
          'luki':{},'rozdzial':{},'styk_noska':{}}
    for name,folder,pics in [('I9',old,baseviews),('I11',new,views)]:
        a=np.load(folder/'Maska.npz');v=a['v'].astype(float);f=a['f']
        mask=readmesh(folder/'Maska.npz');nose=readmesh(folder/'Nos.npz')
        images={n:np.asarray(Image.open(pics/(n+'skos-tof.png')).convert('L'),float) for n in ('','boczne-')}
        stations=[]
        for x in (302,305,308,310,312,314,316,318,320,330,338,342,346):
            end,p=silhouette(v,f,x);row=dict(x=x,dol=end,XYZ_maski=p)
            if x>=330:
                for light,im in images.items():
                    top,how=shadow(im,x,end)
                    key=light or 'neutralne'
                    row[key]={'szerokosc_px':float(end-top) if top else None,'gorna_krawedz':top,'metoda':how}
                    if top is not None:
                        px,py=(np.array([x,top])-OFFSET)/SCALE
                        line=CENTER+H*((px-380)/PIX)-U*((py-370)/PIX)
                        first=[]
                        for label,part in [('Maska',mask),('Nos',nose)]:
                            hits=part.ray_cast(line+200*D,line-200*D)
                            if hits:first.append((hits[0].distance,label,hits[0]))
                        if first:
                            _,owner,hit=min(first,key=lambda k:k[0])
                            row[key]['powierzchnia']=owner
                            row[key]['XYZ_i_normalna']=[list(hit.position),list(hit.normal)]
            stations.append(row)
        data['luki'][name]=stations
        data['rozdzial'][name]=[section(mask,nose,float(z)) for z in np.arange(128.,146.6,.5)]
        contact=[]
        for py in range(544,553):
            y=1/PIX;z=209-(py-370)/PIX
            hits=sorted((float(h.position[0]),n) for n,m in [('Nos',nose),('Maska',mask)] for h in m.ray_cast([-380,y,z],[-215,y,z]))
            contact.append(dict(px=[379,py],Y=y,Z=z,pierwsze_trzy=hits[:3]))
        data['styk_noska'][name]=contact
    return data
if __name__=='__main__':
    pkg,old,new,views,baseviews,out=map(Path,sys.argv[1:7])
    out.write_text(json.dumps(measurements(pkg,old,new,views,baseviews),indent=1,ensure_ascii=False),encoding='utf8')
