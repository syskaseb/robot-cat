from pathlib import Path
from PIL import Image,ImageDraw
import sys,json
from plansze import tile,font
def run(root,views,data,out):
    p=json.loads((root/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
    page=Image.open(root/'referencja/oryginal-plansza.png')
    s=json.loads((views/'scena.json').read_text(encoding='utf8'))['kotwy_w_obrazie']
    board=Image.new('RGB',(1120,600),'#efece7');dr=ImageDraw.Draw(board)
    for i,(name,key,lab) in enumerate([('front','front','przód'),('bok','bok-planszy','lekki skos boczny')]):
        im=page.crop(p[name]['kadr_xyxy']);coef=(80/21)*(1 if i==0 else 34.75/33.5)*740/260
        eye=([29.5,39] if i==0 else [24,41]);ox,oy=s[key]
        src=im.transform((760,740),Image.Transform.AFFINE,(1/coef,0,eye[0]+.5-ox/coef,0,1/coef,eye[1]+.5-oy/coef),Image.Resampling.NEAREST)
        for k,(v,tag) in enumerate([(src,'Ola'),(Image.open(views/(key+'.png')),'I12')]):
            tile(v.crop((65,22,696,355)),((2*i+k)*280,5,280,242),tag+' · '+lab,board)
    d=json.loads(data.read_text(encoding='utf8'));y=275
    dr.text((18,245),'Poziome przekroje muszli obu uszu w modelu · mm',font=font(24),fill='#202225')
    dr.text((18,y+8),'Wysokość       szerokość       przód–tył       zagłębienie misy       ramiona od brzegu do grzbietu (wew. / zew.)',font=font(18),fill='#202225')
    for a,b in zip(d['przekroje'][:3],d['przekroje'][3:]):
        y+=42
        fmt=lambda k:f"{(a[k]+b[k])/2:.1f}".replace('.',',')
        rim=[(x+y)/2 for x,y in zip(a['ramiona_od_krawedzi_do_grzbietu'],b['ramiona_od_krawedzi_do_grzbietu'])]
        for x,t in zip([20,173,312,465,694],[f"{round(a['Z'],1)} Z",fmt('szerokosc'),fmt('obwiednia_X'),fmt('wglebienie_za_cieciwa'),('%.1f / %.1f'%tuple(rim)).replace('.',',')]):
            dr.text((x,y),t,font=font(21),fill='#202225')
    dr.text((18,474),'Stacje ¼, ½, ¾ od nasady I2 ku czubkowi. Podano średnie obu stron. Przód–tył obejmuje całą muszlę.',font=font(18),fill='#202225')
    dr.text((18,510),'Kąty boków od pionu w rzucie czołowym (zewn. / wewn.)     Ola 4,1° / 38,5°     CAD 1,6° / 42,3°',font=font(19),fill='#202225')
    dr.text((18,546),'Zagłębienie zmierzono względem cięciwy grzbietów. Głębokość muszli Oli pozostaje nieustalona.',font=font(18),fill='#202225')
    board.save(out)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
