"""Matched full-assembly frames and material IDs, neutral and both combined extremes."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def run(before,after,out):
    poses=['-20_10','0_0','20_-10']; views=['front','skos-tof','skos-kamera','bok-nos-w-lewo','bok-nos-w-prawo','kark']
    ids=('MG92B_Head_pitch','D19D_YawSaddle')
    names={'front':'Przód','skos-tof':'Od ToF','skos-kamera':'Od kamery','bok-nos-w-lewo':'Profil','bok-nos-w-prawo':'Drugi profil','kark':'Od tyłu'}
    bg='#f6f4ef';im=Image.new('RGB',(1312,1042),bg);d=ImageDraw.Draw(im)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',26)
    d.text((14,8),'Zakładka w ruchu  ·  całe złożenie I5',font=title,fill='#263b3c')
    results={}
    for j,pose in enumerate(poses):
        a,p=map(int,pose.split('_'));y=60+j*316
        d.text((12,y),f'Skręt {a:+d}°, pochylenie {p:+d}°',font=font,fill='#203b3e')
        for i,view in enumerate(views):
            f=pose+'_'+view;x=10+217*i
            old=json.loads((before/(f+'.json')).read_text());new=json.loads((after/(f+'.json')).read_text())
            results[f]={n:[old.get(n,0),new.get(n,0)] for n in ids}
            frame=Image.open(after/(f+'.png')).convert('RGB');frame.thumbnail((214,214),Image.Resampling.LANCZOS)
            im.paste(frame,(x,y+34));d.text((x+1,y+251),names[view],font=font,fill='#203b3e')
    d.text((12,1006),'Te same materiały i oświetlenie co w widokach neutralnych. Liczba odsłoniętych pikseli dotyczy kadru 760 × 740.',font=font,fill='#203b3e')
    im.save(out/'zakladka-w-ruchu.png');(out/'widocznosc.json').write_text(json.dumps(results,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
