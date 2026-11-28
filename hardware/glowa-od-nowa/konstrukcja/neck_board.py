"""Show the real neck in the same light at neutral and opposite limits."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from inspect_scene import run as render
def run(cache,tmp,view,out):
    panels=[];counts={}
    for lab,y,p in [('neutralna',0,0),('lewy',-20,-10),('prawy',20,10)]:
        f=tmp/('poza-'+lab);render(cache,f,pose=(y,p))
        result={}
        for tag in ['front','lewy','prawy','skos','przeciwskos','kark']:
            d=np.load(f/(tag+'-ID.npz'));im=d['id'];names=d['names'];row={}
            for n in ['MG92B_Head_pitch','MG92B_Head_yaw','PITCH_REAL_REMOVABLE_SERVO_SADDLE','D19D_YawSaddle','Pi4B_actual_PCB']:
                idx=np.flatnonzero(names==n)
                if idx.size:row[n]=int((im==idx[0]).sum())
            result[tag]=row
        counts[lab]=result
        if lab=='neutralna':
            panels.extend([(f/'lewy-glowa.png','Sama głowa z osprzętem'),(f/'lewy-calosc.png','Na korpusie, pozycja neutralna'),(f/'kark-calosc.png','Od tyłu, razem z korpusem')])
        else:panels.append((f/('skos-calosc.png' if y<0 else 'przeciwskos-calosc.png'),f'Skręt {y:+}°, pochylenie {p:+}°'))
    panels.append((view/'caly-kot.png','Cały robot, pozycja neutralna'))
    b=Image.new('RGB',(1200,804),'#efece6');pen=ImageDraw.Draw(b);ft=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    for i,(file,label) in enumerate(panels):
        x=(i%3)*400;y=i//3*402
        im=Image.open(file).convert('RGB');im.thumbnail((398,369),Image.Resampling.LANCZOS);b.paste(im,(x+(400-im.width)//2,y+30));pen.text((x+7,y+5),label,font=ft,fill='#303438')
    b.save(view/'kark-i-ruch.png')
    (out/'widocznosc-w-szczelinach.json').write_text(json.dumps(counts,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))

