"""Comparison using the same optical/nose registration and eye registration in both CAD revisions."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np


def boards(package,first,second,out):
    ref=package/'referencja'
    ola=Image.open(ref/'oryginal-plansza.png').convert('RGB')
    sources=json.loads((ref/'wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    bg='#f5f3ee';ink='#243337'
    scale=.27223556437297697
    offset=np.array([244.38281647001497,23.90104764888096])
    def extent(img,box,size):
        return img.transform(size,Image.Transform.EXTENT,tuple(box),Image.Resampling.BICUBIC,fillcolor=img.getpixel((2,2)))
    board=Image.new('RGB',(1468,859),bg);d=ImageDraw.Draw(board)
    d.text((16,8),'Oba otwory optyczne i dół nosa wyznaczają wspólną skalę i położenie skosu.',font=small,fill=ink)
    for col,(label,folder) in enumerate([('Ola · duży rysunek z planszy',None),('I2 · przed zmianą',first),('I3 · poduszki i broda',second)]):
        x=12+487*col;d.text((x,39),label,font=font,fill=ink)
        for row,n in enumerate(['skos-tof','boczne-skos-tof']):
            y=82+row*385
            box=np.array([280.,119.,396.,206.])
            if folder:
                path=folder/(n+'.png')
                if col==1 and n.startswith('boczne') and not path.is_file():
                    path=Path(__file__).resolve().parent/'widoki/I2-boczne-skos-tof.png'
                im=Image.open(path).convert('RGB')
                im=extent(im,(box-np.tile(offset,2))/scale,(478,358))
            else:im=ola.crop(tuple(box)).resize((478,358),Image.Resampling.NEAREST)
            board.paste(im,(x,y))
            if folder:d.text((x,y+358),'Światło neutralne' if row==0 else 'Światło boczne',font=small,fill=ink)
    board.save(out/'Ola-I2-I3-skos.png',optimize=True)
    sheet=Image.new('RGB',(1404,845),bg);d=ImageDraw.Draw(sheet)
    ref_scene=json.loads((package/'widoki/scena.json').read_text(encoding='utf8'))
    for row,(key,n,title) in enumerate([('front','front','Przód'),('bok','bok-planszy','Boczny rysunek · CAD 17°/4°')]):
        for col,(lab,folder) in enumerate([('Ola',None),('I2',first),('I3',second)]):
            x=10+col*465;y=12+row*411
            header=lab+'  ·  '+('przód' if key=='front' else ('bok z planszy' if folder is None else 'skos boczny 17°/4°'))
            d.text((x,y),header,font=font,fill=ink)
            box=np.array([0.,0.,61.,66.] if key=='front' else [1.,1.,63.,66.])
            size=(round(351*(box[2]-box[0])/(box[3]-box[1])),351)
            if folder is None:
                crop=ola.crop(sources[key]['kadr_xyxy'])
                im=crop.crop(tuple(box)).resize(size,Image.Resampling.NEAREST)
            else:
                a=Image.open(folder/(n+'.png')).convert('RGB')
                if key=='front':
                    eye=np.array([380.,425.]);anchor=np.array([30.,39.]);pixels=218./21.
                else:
                    eye=np.array(ref_scene['kotwy_w_obrazie']['bok-planszy'])+np.array([4.125,.125])*740/260
                    anchor=np.array([24.,41.]);pixels=80/21*34.75/33.5*740/260
                corners=(box-np.tile(anchor+.5,2))*pixels+np.tile(eye,2)
                im=extent(a,corners,size)
            sheet.paste(im,(x+(448-size[0])//2,y+41))
    d.text((18,812),'Ta sama skala obu osi w obrębie każdego rzutu. Pozycję wyznaczają widoczne oprawy oczu.',font=small,fill=ink)
    sheet.save(out/'Ola-I2-I3-front-bok.png',optimize=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('pakiet','i2','i3','wynik'):p.add_argument('--'+n,required=True,type=Path)
    a=p.parse_args();boards(a.pakiet,a.i2,a.i3,a.wynik)
