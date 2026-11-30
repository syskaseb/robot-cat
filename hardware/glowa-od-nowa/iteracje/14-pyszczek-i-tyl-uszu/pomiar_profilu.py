"""Matched side projection and independent median section from reopened face parts."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
import trimesh
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"iteracje/06-profil"))
from profil import frame,measure,reference,S
base=Path(sys.argv[1]); name=sys.argv[2]
data={}
for n in ('Nos','Potylica','Maska','Oko_Cam','Oko_ToF'):
    with np.load(base/(n+'.npz')) as d: data[n]=(d['v'].astype(float),d['f'])
def crossings(seg,h):
    a=seg[:,0];b=seg[:,1];hit=(a[:,1]>h)!=(b[:,1]>h)
    return a[hit,0]+(h-a[hit,1])*(b[hit,0]-a[hit,0])/(b[hit,1]-a[hit,1])
def acute(slope):return float(np.degrees(np.arctan(abs(slope))))
def median_profiles(y):
    seg=[]
    for n in ('Maska','Nos'):
        v,f=data[n]
        mesh=trimesh.Trimesh(vertices=v,faces=f,process=False)
        ls=trimesh.intersections.mesh_plane(mesh,[0,1,0],[0,y,0])
        if len(ls):seg.append(ls[:,:,[0,2]])
    seg=np.concatenate(seg)
    out=[]
    for lo,hi in ((30,35),(36,40),(44,47),(52,57)):
        vs=np.arange(lo,hi+.01,.25)
        z=190-(vs-40.905)*S
        xs=[crossings(seg,h).min() for h in z]
        out.append(90-acute(np.polyfit(z,xs,1)[0]))
    x=(np.arange(19,30)-22.798)*S-255.85
    z=[crossings(seg[:,:,::-1],u).min() for u in x]
    out.append(acute(np.polyfit(x,z,1)[0]))
    return out
def projected_chin():
    v,f=data['Maska'];uv=(v-[-255.85,-40,190])@frame(17,4).T/S+[22.956,40.968]
    e=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));s=uv[e][:,:,::-1]
    x=np.arange(19,30);y=[crossings(s,u).max() for u in x]
    return acute(np.polyfit(x,y,1)[0])
crop=np.asarray(Image.open(root/'referencja/oryginal-plansza.png').convert('L').crop((959,75,1030,155)),float)
def original_chin():
    xs=np.arange(19,30);ys=[]
    for x in xs:
        col=crop[:,x];j=54+np.flatnonzero((col[54:70]<125)&(col[55:71]>=125))[0]
        ys.append(j+(125-col[j])/(col[j+1]-col[j]))
    return acute(np.polyfit(xs,ys,1)[0])
angles=lambda j:list(j['styczne_deg'])
ref=angles(reference(root))+[original_chin()]
cad=angles(measure(data,17,4))+[projected_chin()]
result={'model':name,'kolejnosc':['czolo','czolo-nos','grzbiet przed czubkiem','spadek od nosa ku brodzie','spod brody'],'Ola':ref,'CAD_rzut':cad,'CAD_Y0':median_profiles(0),'CAD_Y_minus12':median_profiles(-12),'CAD_Y_plus12':median_profiles(12)}
out=Path(sys.argv[3]);out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(name,'Ola',np.round(ref,1),'CAD',np.round(cad,1),'Y0',np.round(result['CAD_Y0'],1))
