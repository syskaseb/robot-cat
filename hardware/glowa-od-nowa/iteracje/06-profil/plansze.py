"""Matched eye-registered side contours and comparable original/full assembly views."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from profil import S
def run(pkg,base,out):
    source=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    scene=json.loads((out/'widoki/scena.json').read_text())
    data=json.loads((out/'profile.json').read_text())
    reg=json.loads((out/'rejestracja-I5.json').read_text())
    paper='#f5f2ec';ink='#172e35'
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    board=Image.new('RGB',(1272,906),paper);draw=ImageDraw.Draw(board)
    draw.text((12,5),'Profil głowy   /   ta sama skala względem oka',font=title,fill=ink)
    size=(376,376);rect=np.array([0.,4.,60.,64.]);side=source.crop((959,75,1030,155))
    def tile(im,box):return im.convert('RGB').transform(size,Image.Transform.EXTENT,tuple(box),Image.Resampling.BICUBIC,fillcolor=im.convert('RGB').getpixel((0,0)))
    def side_view(folder,key,name):
        pos=np.array(scene['kotwy_w_obrazie'][name]);q=np.array(reg[key]['kotwa'])
        return tile(Image.open(folder/(name+'.png')),(rect-np.tile(q,2))*S*740/260+np.tile(pos,2))
    for i,(im,t) in enumerate([(tile(side,rect),'Ola · oryginalny rysunek boczny'),(side_view(base,'17_4','bok-planszy'),'I5 · lekki skos'),(side_view(out/'widoki','17_4','bok-planszy'),'I6 · ten sam skos')]):
        x=9+422*i;draw.text((x,47),t,font=font,fill=ink);board.paste(im,(x,73))
    zoom=np.array(size)/(rect[2:]-rect[:2]);overlay=tile(side,rect);ov=ImageDraw.Draw(overlay)
    def point(u,v):return tuple((np.array([u,v])-rect[:2])*zoom)
    for tag,color in [('Ola','#082921'),('I5','#dc7832'),('I6','#176aa2')]:
        r=data[tag] if tag=='Ola' else data[tag]['17_4']
        for idx in (1,2):
            selected=[p for p in r['rows'] if idx==1 or 28<=p[0]<=46]
            ov.line([point(p[idx][0],p[0]) for p in selected],fill=color,width=2)
        for v in ('G','N'):
            x,y=point(*r[v]);ov.ellipse([x-3,y-3,x+3,y+3],fill=color)
    for i,(im,t) in enumerate([(overlay,'Obrys i punkty G/N · skos'),(side_view(base,'0_0','bok-nos-w-lewo'),'I5 · rzeczywisty bok CAD'),(side_view(out/'widoki','0_0','bok-nos-w-lewo'),'I6 · rzeczywisty bok CAD')]):
        x=9+i*422;draw.text((x,460),t,font=font,fill=ink);board.paste(im,(x,489))
    for x,t,c in [(12,'Ola','#082921'),(90,'I5','#dc7832'),(157,'I6','#176aa2')]:draw.text((x,872),t,fill=c,font=title)
    draw.text((245,878),'Kotwa: bliższa oprawa. Tylna linia tylko w odsłoniętym zakresie rysunku.',font=font,fill=ink)
    board.save(out/'Ola-I5-I6-profil.png')
    b=Image.new('RGB',(1302,1049),paper);d=ImageDraw.Draw(b)
    d.text((12,7),'Pyszczek   /   rzeczywiste złożenie w dwóch światłach',font=title,fill=ink)
    ofs=np.array([244.38281647001497,23.90104764888096]);scale=.27223556437297697
    rect3=np.array([275.,108.,406.,209.]);cut=(rect3-np.tile(ofs,2))/scale;ts=(369,282)
    d.text((10,48),'Ola · strona 6',font=font,fill=ink)
    b.paste(source.crop(tuple(rect3)).resize(ts,Image.Resampling.NEAREST),(10,76))
    d.text((10,387),'Ola · mały front',font=font,fill=ink)
    ref=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']['front']['kadr_xyxy']
    im=source.crop(ref);im.thumbnail(ts);sc=im.resize((im.width*4,im.height*4),Image.Resampling.NEAREST);b.paste(sc,(12,416))
    d.multiline_text((12,765),'Po prawej ten sam kadr dla I5 i I6.\nPierwsza para odpowiada skosowi Oli.\nDruga pokazuje przeciwległy policzek.',font=font,fill=ink,spacing=8)
    for j,(tag,folder) in enumerate([('I5',base),('I6',out/'widoki')]):
        for i,name in enumerate(['skos-tof','boczne-skos-tof','skos-kamera','boczne-skos-kamera']):
            x=410+446*j;y=47+247*i
            d.text((x,y),tag+' · '+('ToF' if 'tof' in name else 'kamera')+' · '+('boczne' if 'boczne' in name else 'neutralne'),font=font,fill=ink)
            img=Image.open(folder/(name+'.png')).convert('RGB')
            box=cut.copy()
            if 'kamera' in name:box[[0,2]]=img.width-cut[[2,0]]
            im=img.transform((287,221),Image.Transform.EXTENT,tuple(box),Image.Resampling.BICUBIC,fillcolor=img.getpixel((0,0)))
            b.paste(im,(x,y+24))
    b.save(out/'Ola-I5-I6-pyszczek.png')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
