"""Like-for-like face, rim, wall and nose measurements on reopened FreeCAD meshes."""
from pathlib import Path
import numpy as np,json,sys
from scipy.spatial import cKDTree
from mesh_core import readmesh
from podzial import rgba
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def mesh(folder,name):
    a=np.load(folder/(name+'.npz'))
    return a['v'].astype(float),a['f']
def triangles(folder,name):
    v,f=mesh(folder,name)
    return v[f]
def xyz(t):return np.asarray(t,dtype=float)

def run(legacy,p,read,parents,src,model,out):
    old=triangles(legacy,'Maska');new=triangles(read,'Maska')
    a=np.load(parents);parent=a['parents']
    reg=np.array([11.5,0,0])
    # Exact check of every original whole triangle in the forward slab; it
    # includes both outside lobes, all four grooves, the socket and inner skin.
    ids=np.flatnonzero(old[:,:,0].max(axis=1)<=-237.)
    faces=np.flatnonzero(np.isin(parent,ids))
    assert np.array_equal(np.sort(parent[faces]),ids)
    diff=new[faces]+reg-old[parent[faces]]
    col0=rgba(src,'Maska');col1=rgba(model,'Maska')
    err=float(abs(diff).max())
    assert err<.00014 and np.array_equal(col0[parent[faces]],col1[faces])
    eye={}
    for n in ('Nos','Oko_Cam','Oko_ToF','Rygiel_nosa'):
        eye[n]=float(abs(triangles(read,n)+reg-triangles(legacy,n)).max())
    def nose(rd):
        v,_=mesh(rd,'Maska');nose,_=mesh(rd,'Nos')
        sel=(abs(v[:,1])>9.)&(abs(v[:,1])<52.)&(v[:,2]>134.)&(v[:,2]<162.)
        point=v[sel][np.argmin(v[sel,0])]
        return dict(biegun_poduszki_mm=point.tolist(),nos_przed_poduszka_mm=float(point[0]-nose[:,0].min()))
    result=dict(poduszki=dict(x_V1b_do_mm=-237.,przesuniecie_mm=[-11.5,0,0],liczba_trojkatow=len(ids),maks_blad_wspolrzednej_mm=err,RMS_odleglosci_mm=float(np.mean(np.sum(diff**2,axis=2))**.5),kolory_identyczne=True,odchylenie_geometrii_opraw_nosa_rygla_mm=eye,bieguny={k:nose(rd) for k,rd in [('V1b',legacy),('P',p),('wynik',read)]}))
    surfaces=[readmesh(rd/'Potylica.npz') for rd in (p,read)]
    ts=[triangles(rd,'Potylica') for rd in (p,read)]
    refined_file=parents.parent/'Potylica-podzial.npz'
    refined=np.load(refined_file)
    ts[0]=refined['v'][refined['f']].astype(float)
    surfaces[0]=readmesh(refined_file)
    delta=ts[1]-ts[0]
    assert delta.shape==ts[0].shape
    result['czubki_max_mm']=float(abs(delta[ts[0][:,:,2]>284.5]).max())
    result['potylica_srodkowa_max_mm']=float(abs(delta[abs(ts[0][:,:,1])<12.]).max())
    # Correspond the first struck P facet to the very same facet of the result.
    tree=cKDTree(ts[0].mean(axis=1))
    mr=surfaces[0].to_mesh();mc=mr.vert_properties[:,:3][mr.tri_verts].mean(axis=1)
    rays=[]
    for side in (-1,1):
        for x in range(-198,-177,3):
            for y in range(25,53,3):
                rays.append(('rant',side,[x,side*y,313],[x,side*y,235]))
        for z in np.arange(204.,233.,2.5):
            for deg in np.arange(33.,69.,3.):
                vec=xyz([np.cos(np.radians(deg)),side*np.sin(np.radians(deg)),0])
                center=xyz([-214.,0.,z]);rays.append(('nasada',side,center+125*vec,center+30*vec))
    walls=[]
    for zone,side,start,end in rays:
        hits=surfaces[0].ray_cast(start,end)
        if not hits:continue
        dist,i=tree.query(mc[hits[0].face_id])
        assert dist<.001
        if abs(delta[i]).max()<.03:continue
        row=[]
        for t,m in zip(ts,surfaces):
            tri=t[i];pos=tri.mean(axis=0);n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);n/=np.linalg.norm(n)
            h=m.ray_cast(pos-.005*n,pos-90*n)
            if not h:break
            row.append(float(np.linalg.norm(xyz(h[0].position)-pos)))
        if len(row)==2:walls.append(dict(strefa=zone,strona=side,trojkat=int(i),P_xyz=ts[0][i].mean(0).round(3).tolist(),P_mm=row[0],wynik_mm=row[1]))
    result['scianki_po_normalnej']=walls
    for zone in ('rant','nasada'):
        sample=[r for r in walls if r['strefa']==zone]
        result[zone+'_mm']={k:[float(u) for u in np.percentile([r[k] for r in sample],[0,10,50,90,100])] for k in ('P_mm','wynik_mm')}
    fig,ax=plt.subplots(1,2,figsize=(10,4.1),constrained_layout=True)
    sections=[]
    for name,m in zip(['P','wynik'],surfaces):
        for sign in (-1,1):
            values=[]
            for z in np.arange(201.,234.1,.5):
                h=m.ray_cast([-170,sign*120,z],[-170,sign*40,z]);values.append([z,abs(h[0].position[1])])
            pts=np.array(values);sections.append(dict(czesc=name,strona=sign,przekroj_X_m170=values))
            if sign>0:ax[0].plot(pts[:,1],pts[:,0],label=name);ax[0].set(xlabel='Odległość od osi Y [mm]',ylabel='Z [mm]',title='Tylna nasada przy X = −170 mm')
        ang=np.arange(29.,70.1,.5)
        for z in [215.]:
            rr=[]
            for q in np.radians(ang):
                c=xyz([-214.,0.,z]);d=xyz([np.cos(q),np.sin(q),0]);h=m.ray_cast(c+125*d,c+30*d)
                rr.append(np.linalg.norm(xyz(h[0].position)-c))
            ax[1].plot(ang,rr,label=name);sections[-1]['profil_promieniowy_Z215']=np.c_[ang,rr].tolist()
            ax[1].set(xlabel='Kąt od osi podłużnej [°]',ylabel='Promień przekroju [mm]',title='Boczny występ pod uchem')
    for axis in ax:axis.legend();axis.grid(alpha=.22)
    result['przekroje']=sections
    fig.savefig(out/'przekroje.png',dpi=135)
    (out/'pomiar.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
    print({k:v for k,v in result.items() if k not in ('scianki_po_normalnej','przekroje')},flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:8]))
