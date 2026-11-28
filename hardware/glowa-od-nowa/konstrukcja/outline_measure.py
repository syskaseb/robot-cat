"""Actual orthographic projections of reopened meshes at the scale of the two original crops."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from head_profiles import SF,SS,EZ
from head_parts import eye_coordinate

def unit(v):return np.asarray(v)/np.linalg.norm(v)
def project(v,direction,eye,anchor,scale):
    d=unit(direction);right=unit(np.cross([0,0,1],d));up=np.cross(d,right)
    return np.asarray(anchor)+np.column_stack(((v-eye)@right,-(v-eye)@up))/scale
def section(tri,row,axis,minimum):
    other=1-axis
    active=tri[(tri[:,:,axis].min(1)<=row)&(tri[:,:,axis].max(1)>=row)]
    hits=[]
    for a,b in ((0,1),(1,2),(2,0)):
        p,q=active[:,a],active[:,b];den=q[:,axis]-p[:,axis];select=(np.abs(den)>1e-9)&((p[:,axis]-row)*(q[:,axis]-row)<=0)
        p,q,den=p[select],q[select],den[select]
        if len(p):hits.append(p[:,other]+(q[:,other]-p[:,other])*(row-p[:,axis])/den)
    if not hits:return None
    val=np.concatenate(hits);return float(val.min() if minimum else val.max())
def hull_row(target,tri,factor=12):
    # Use the exterior of the complete projected shell. In the almost-horizontal
    # underside a horizontal scanline can jump to the opposite side of the neck.
    from scipy.ndimage import binary_erosion
    from scipy.spatial import cKDTree
    margin=np.array([24,20]);im=Image.new('1',(125*factor,126*factor),0);draw=ImageDraw.Draw(im)
    coords=np.rint((tri+margin)*factor).astype(int).reshape(-1,6)
    for xy in coords:draw.polygon(tuple(xy.tolist()),fill=1)
    filled=np.asarray(im,dtype=bool);perimeter=filled & ~binary_erosion(filled)
    yy,xx=np.where(perimeter);points=np.column_stack((xx,yy))/factor-margin
    _,idx=cKDTree(points).query(target)
    return points[idx].tolist()
def group(arr):
    return np.concatenate(arr)
def run(reopened,ref,out):
    out.mkdir(exist_ok=True,parents=True)
    m=json.loads((ref/'wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
    allmesh=[]
    for n in ('Maska','Potylica','Nos','Oko_Cam','Oko_ToF'):
        d=np.load(reopened/(n+'.npz'));allmesh.append((n,d['v'],d['f']))
    data={}
    target=m['bok']['obrys']['czolo_nos_broda_xy_px'];r=m['front']['obrys']['policzki_xlewy_y_xprawy']
    proj_front={n:project(v,[-1,0,0],[-255.85,0,EZ],[29.5,39],SF) for n,v,_ in allmesh}
    tri=group([proj_front[n][f] for n,v,f in allmesh])
    cheeks=[[section(tri,y,1,True),y,section(tri,y,1,False)] for _,y,_ in r]
    qeye=eye_coordinate('ToF')[1]
    for yaw,pitch in [(0,0),(12,2),(17,4),(22,6)]:
        y,p=np.radians([yaw,pitch]);direction=[-np.sin(y)*np.cos(p),-np.cos(y)*np.cos(p),np.sin(p)]
        t=group([project(v,direction,qeye,[24,41],SS)[f] for _,v,f in allmesh])
        trace=hull_row(target,t)
        err=[float(np.linalg.norm(np.asarray(p)-q)) for p,q in zip(trace,target) if p[0] is not None]
        data[f'{yaw}/{pitch}']=dict(linia=trace,sredni_blad_px=float(np.mean(err)),maks_px=float(max(err)))
    nose=proj_front['Nos'];tips=proj_front['Potylica'];top=tips[tips[:,1]<tips[:,1].min()+.15];values={
        'rozstaw_oczu_mm':80.,'szerokosc_nosa_do_E':float(np.ptp(nose[:,0])/21),'dol_nosa_ponizej_oczu_E':float((nose[:,1].max()-39)/21),
        'rozstaw_czubkow_do_E':float(np.ptp(top[:,0])/21),'policzki_max_mm':float(max(b-a for a,y,b in cheeks)*SF)}
    (out/'obrys-odczyt.json').write_text(json.dumps(dict(bok=data,front=cheeks,wymiary=values,
      zasada='Oś ciemnych opraw, skale izotropowe osobne z planszy; nominalny lekki skos 17/4. Błędy w małym obrazie. Obrys autora i projekcja CAD mają niepewną kamerę.'),ensure_ascii=False,indent=2),encoding='utf8')
    source=Image.open(ref/'oryginal-plansza.png').convert('RGB');panel=Image.new('RGB',(1160,670),'#efede9');pen=ImageDraw.Draw(panel);ft=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    for i,k in enumerate(['front','bok']):
        crop=source.crop(m[k]['kadr_xyxy']);scale=7;im=crop.resize((crop.width*scale,crop.height*scale),Image.Resampling.NEAREST);draw=ImageDraw.Draw(im)
        def trace(points,color):
            q=[((x+.5)*scale,(y+.5)*scale) for x,y in points if x is not None and y is not None]
            draw.line(q,fill=color,width=3)
        if k=='bok':
            trace(target,'#d38d18');trace(data['17/4']['linia'],'#0799be')
        else:
            for rows,color in [(r,'#d38d18'),(cheeks,'#0799be')]:
                for idx in (0,2):trace([(p[idx],p[1]) for p in rows],color)
        x=i*580+10;panel.paste(im,(x,46));pen.text((x,12),'Przód · szerokość policzków' if i==0 else 'Rysunek boczny · czoło, nos i broda',font=ft,fill='#293035')
    pen.text((10,620),'Złoty — ślad na planszy Oli     Niebieski — przekrój rzutowanej powłoki CAD',font=ft,fill='#273238')
    pen.text((10,645),'Kotwy: środki opraw. W prawym panelu kamera CAD ma 17° skosu i 4° wzniesienia. Jeden piksel planszy to około 4 mm w tym dopasowaniu.',font=ft,fill='#273238')
    panel.save(out/'obrys-Ola-CAD.png')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
