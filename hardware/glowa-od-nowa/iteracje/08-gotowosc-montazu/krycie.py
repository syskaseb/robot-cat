"""Exterior sightlines through the modified rear bay and common cable exit.
Only real external print stock counts as a guard. Report both the earlier and the new first hit.
"""
from pathlib import Path
import sys,json,numpy as np
from collections import Counter
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from neck_fit import joint,Y
from inspect_scene import classify
def getmesh(file):
 with np.load(file)as d:return mn.meshFromFacesVerts(d['f'].astype('i'),d['v'].astype('f'))
def hit(mesh,p,v):
 a=mr.rayMeshIntersect(mesh,mr.Line3f(mr.Vector3f(*p),mr.Vector3f(*v)),.005,650.)
 return float(a.distanceAlongLine) if a else 999.
def check(base,new,sc,out):
 guards=['Kolnierz_staly','D24_FrontLowerShroud','D24_AftSkin','D24_BatteryDoor','E19_ForeLid','E19_RearLid','E19_RearBase']
 targets=['MG92B_Head_yaw','MG92B_Head_pitch','PITCH_REAL_REMOVABLE_SERVO_SADDLE','D19D_YawSaddle','H19_FrontFrame_Print']
 other=['Maska','Potylica','Jarzmo']+targets
 shell=[getmesh(d/'Oslona_Yaw.npz')for d in (base,new)]
 # One BVH for disconnected exterior skins; all triangles retain their original positions.
 vs=[];fs=[];off=0
 for n in guards:
  with np.load(sc/(n+'.npz'))as d:v=d['v'];f=d['f']
  vs.append(v);fs.append(f+off);off+=len(v)
 fixed=mn.meshFromFacesVerts(np.concatenate(fs).astype('i'),np.concatenate(vs).astype('f'))
 meshes={n:getmesh(sc/(n+'.npz')) for n in other};rows=[]
 for yaw in [-20,-10,0,10,20]:
  ext=0;openrays=[]
  for a in np.arange(-58.,75.1,4.):
   az=np.radians(a+yaw);dir2=np.array([np.cos(az),np.sin(az)])
   for z in np.arange(129.5,169.6,4.):
    p=np.r_[Y[:2]+79.*dir2,z]
    for side in (-36.,0.,36.):
     for up in (-45.,-20.,0.,20.,45.):
      h,l=np.radians([a+yaw+side,up]);v=np.array([np.cos(h)*np.cos(l),np.sin(h)*np.cos(l),np.sin(l)])
      if hit(fixed,p,v)<650.:ext+=1;continue
      openrays.append((p+310*v,-v))
  for pitch in (-10,0,10):
   before=Counter();after=Counter();changed=Counter()
   frames={g:(joint(yaw,pitch if g=='pitch' else 0) if g!='fixed' else (np.eye(3),np.zeros(3)))for g in ['fixed','yaw','pitch']}
   for p,v in openrays:
    rays={g:(R.T@(p-T),R.T@v) for g,(R,T) in frames.items()}
    others=[(hit(m,*rays[classify(n)]),n)for n,m in meshes.items()]+[(hit(fixed,p,v),'osłona stała'),(650.,'wolne')]
    h,n=min(others);w=[('Oslona_Yaw' if hit(s,*rays['yaw'])<h else n)for s in shell]
    before[w[0]]+=1;after[w[1]]+=1
    if w[0]!=w[1]:changed[w[0]+' → '+w[1]]+=1
   rows.append(dict(yaw=yaw,pitch=pitch,zasloniete_od_zewnatrz=ext,bez_stalego_poszycia_na_zewnatrz=len(openrays),I7=dict(before),I8=dict(after),zmiany=dict(changed)))
  print('yaw',yaw,ext,len(openrays),flush=True)
 out.write_text(json.dumps(dict(promien_startowy_mm=79,azymuty_stopnie=[-58,74,4],wysokosci_mm=[129.5,169.5,4],pozy=rows),ensure_ascii=False,indent=1))
if __name__=='__main__':check(*map(Path,sys.argv[1:5]))
