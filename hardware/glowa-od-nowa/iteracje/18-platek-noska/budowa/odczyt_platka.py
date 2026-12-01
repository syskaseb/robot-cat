"""Verify which actual printed body closes the nostril openings in three views and section
the sagittal skin and the material adjacent to them in the reopened document."""
from pathlib import Path
import numpy as np,json
from mesh_core import readmesh
from obwod import B,off,BACK
from podparcie_skrzydelek import projection,bottom
def rays(sh,start,d,l=180.):
    return sh.ray_cast(start,start+d*l)
def ht(sh,y,z):
    return rays(sh,np.array([-355.,y,z]),np.array([1.,0.,0.]))[0].position[0]
def probe(oldread,read,out):
    old={n:readmesh(oldread/(n+'.npz')) for n in ('Maska','Nos','Rygiel_nosa')}
    new={n:readmesh(read/(n+'.npz')) for n in old}
    data={'promienie':{},'podzial':{},'material':{}}
    def label(parts,origin,dir):
        hit=[(h[0].distance,k) for k,s in parts.items() if (h:=rays(s,origin,dir))]
        return min(hit)[1] if hit else 'przeswit'
    for name,d in [('front',[1.,0,0]),('od_kamery',[.8,-.58,-.155]),('od_ToF',[.8,.58,-.155])]:
        d=np.asarray(d);d/=np.linalg.norm(d)
        # 0.49 mm sampling at the two lower wings. All rays use the same head pose.
        by_side={}
        for sign in (-1,1):
            count={'Maska':0,'Rygiel_nosa':0,'przeswit':0}
            for absy in np.arange(3.35,11.02,.49):
                for z in np.arange(150.15,159.20,.49):
                    world=np.array([-298.1,sign*absy,z])@B.T+off
                    start=world-48.*d
                    if label(old,start,d)=='Nos':
                        after=label(new,start,d)
                        if after!='Nos':count[after]+=1
            by_side[str(sign)]=count
            assert not count['przeswit'] and not count['Rygiel_nosa']
        data['promienie'][name]=by_side
    for name,allparts,folder in [('U3',old,oldread),('V1',new,read)]:
        points=np.load(folder/'Nos.npz')['v'];cz=points[(points[:,0]<-280.)&(abs(points[:,1])<2.),2].min()
        rows=[]
        for h in [.6,1.,1.5,2.,2.5,3.,4.,5.]:
            xs=[ht(allparts['Maska'],y,cz-h) for y in [-1.5,0.,1.5]]
            rows.append(dict(ponizej_konca_mm=h,X_mm=xs,cofniecie_srodka_mm=xs[1]-.5*(xs[0]+xs[2])))
        data['podzial'][name]=dict(koniec_Z_mm=float(cz),przekroje=rows)
    m,n=(new[k].transform(BACK) for k in ['Maska','Nos'])
    edge=projection(n,.265)
    for name,s,stations,offset in [('grafit_pod_skrzydlami',m,[4.9,5.7,6.6,7.4,8.2,9.0,9.8],-.60),('podparcie_1_5_mm',m,[4.9,5.7,6.6,7.4,8.2,9.0,9.8],-1.5),('podparcie_3_mm',m,[4.9,5.7,6.6,7.4,8.2,9.0,9.8],-3.),('braz_nad_wcieciem',n,[5.3,6.1,6.9,7.6,8.2,8.9,9.6],1.70)]:
        rows=[]
        for sign in [-1,1]:
            for width in stations:
                y=sign*width;z=bottom(edge,y)+offset
                hit=rays(s,np.array([-345.,y,z]),np.array([1.,0,0]))
                if not hit:raise ValueError((name,y,z))
                p=np.array(hit[0].position);normal=np.array(hit[0].normal)
                normal/=np.linalg.norm(normal)
                inner=rays(s,p-.002*normal,-normal,65.)
                if not inner:raise ValueError(('missing wall',p.tolist()))
                width=float(np.linalg.norm(inner[0].position-p))
                rows.append(dict(YZ_mm=[y,z],grubosc_po_normalnej_mm=width))
        data['material'][name]=dict(min_probki_mm=min(x['grubosc_po_normalnej_mm'] for x in rows),sekcje=rows)
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print(data['promienie']);print([(n,t['min_probki_mm']) for n,t in data['material'].items()])
    print([round(r['cofniecie_srodka_mm'],3) for r in data['podzial']['V1']['przekroje']])
if __name__=='__main__':
    import sys
    probe(*map(Path,sys.argv[1:4]))
