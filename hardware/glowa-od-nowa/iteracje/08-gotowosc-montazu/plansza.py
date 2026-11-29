"""Use the saved front and matched skews, and real first-hit part IDs for the motor crop."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def font(size):return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size)
def panel(board,im,xy,wh,label):
 x,y=xy;w,h=wh;im=im.convert('RGB');im.thumbnail((w,h-30),Image.Resampling.LANCZOS);board.paste(im,(x+(w-im.width)//2,y+29));ImageDraw.Draw(board).text((x+7,y+2),label,font=font(18),fill='#232a2b')
def art(pkg,old,new,ids0,ids1,out):
 b=Image.new('RGB',(1200,817),'#eeeae4')
 ref=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']['front']['kadr_xyxy']
 src=Image.open(pkg/'referencja/oryginal-plansza.png').crop(ref).resize((360,370),Image.Resampling.NEAREST)
 panel(b,src,(0,0),(400,401),'Ola · front, plansza „Wymiary”')
 for i,(tag,folder) in enumerate([('I7',old),('I8',new)]):
  panel(b,Image.open(folder/'front.png'),(400*(i+1),0),(400,401),tag+' · front złożenia')
 name='-20_10_bok-nos-w-lewo';paths=[ids0,ids1]
 panel(b,Image.open(ids1/(name+'.png')),(0,411),(400,401),'I8 · skręt −20°, pochylenie +10°')
 refid=np.load(ids0/(name+'-id.npz'));k=refid['names'].tolist().index('MG92B_Head_pitch');r,c=np.where(refid['id']==k);cx=int(np.median(c));cy=int(np.median(r));crop=(cx-67,cy-50,cx+68,cy+51)
 rows=[]
 for i,dr in enumerate(paths):
  idx=np.load(dr/(name+'-id.npz'));n=int(np.sum(idx['id']==idx['names'].tolist().index('MG92B_Head_pitch')))
  im=Image.open(dr/(name+'.png')).crop(crop).resize((391,292),Image.Resampling.NEAREST)
  panel(b,im,((i+1)*400,411),(400,370),f'I{7+i} · ten sam detal, serwo {n} px')
 b.save(out/'Ola-I7-I8.png')
 for f in sorted(ids1.glob('*-id.npz')):
  prev=np.load(ids0/f.name);curr=np.load(f)
  for obj in ['MG92B_Head_pitch','MG92B_Head_yaw','D19D_YawSaddle','PITCH_REAL_REMOVABLE_SERVO_SADDLE','H19_FrontFrame_Print']:
   masks=[p['id']==p['names'].tolist().index(obj) for p in (prev,curr)]
   rows.append([f.stem[:-3],obj,int(masks[0].sum()),int(masks[1].sum()),int((masks[1]&~masks[0]).sum())])
 pixels={}
 for n in ('front','skos-tof','skos-kamera','boczne-front','boczne-skos-tof','boczne-skos-kamera'):
  a=np.asarray(Image.open(old/(n+'.png')).convert('RGB'));c=np.asarray(Image.open(new/(n+'.png')).convert('RGB'));d=np.abs(a.astype(int)-c.astype(int)).max(2)
  y,x=np.where(d>2);pixels[n]={'zmienione_px_RGB_ponad2':len(y),'bbox_px':[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y)else None}
  pose=n.removeprefix('boczne-');aids=np.load(ids1/('0_0_'+pose+'-id.npz'));labels=aids['names'].tolist();mask=np.isin(aids['id'],[labels.index(k)for k in ['Maska','Nos','Oko_Cam','Oko_ToF','D21_ToF','D21_Camera_OEM']]);pixels[n]['zmiany_na_widocznej_twarzy_px']=int(np.sum((d>2) & mask))
 (out/'widocznosc.json').write_text(json.dumps(dict(kadr=[760,740],identyfikatory=rows,porownanie_swiatel=pixels),indent=1))
if __name__=='__main__':art(*map(Path,sys.argv[1:7]))
