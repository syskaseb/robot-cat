"""Compare the author's full projections and both native assemblies at fixed scale."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from profil import S
from duzy_skos import ORIGIN,S as BIG
PAPER='#f3f0e9';INK='#26363a'
def label(d,x,y,s,big=False):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if big else '')+'.ttf',21 if big else 16),fill=INK)
def tile(im,rect,size,source=False):
    return im.convert('RGB').transform(size,Image.Transform.EXTENT,tuple(rect),Image.Resampling.NEAREST if source else Image.Resampling.BICUBIC,fillcolor='#efede8')
def run(pkg,out):
    before=pkg/'iteracje/09-nosek-i-stoki/widoki';after=out/'widoki'
    orig=Image.open(pkg/'referencja/oryginal-plansza.png')
    par=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']
    d=json.loads((out/'obrysy.json').read_text());meta=json.loads((after/'scena.json').read_text())
    reg=json.loads((out/'kotwy-I9.json').read_text())
    board=Image.new('RGB',(1158,1130),PAPER);draw=ImageDraw.Draw(board)
    label(draw,12,8,'Sklepienie i potylica między uszami a szyją',True)
    for j,s in enumerate(['Ola · plansza „Wymiary”','I9 · pozycja odniesienia','I10 · wspólna skala i lampy']):
        label(draw,j*382+12,40,s,True)
    for i,(kind,name) in enumerate([('bok','bok-planszy'),('large','skos-tof'),('front','front')]):
        y=(78,431,794)[i]
        if kind=='large':
            srcbox=np.array([278.,23.,457.,198.]);box=(srcbox-np.tile(ORIGIN,2))/BIG
            ref=tile(orig,srcbox,(350,338),True)
        else:
            rect=par[kind]['kadr_xyxy'];ref0=orig.crop(rect)
            sw,sh=ref0.size
            # A common rectangle in source pixels with the full head and the visible neck.
            cut=np.array([0,0,sw,sh],float)
            target=reg['17_4']['kotwa'] if kind=='bok' else [30,39]
            anchor=np.array(meta['kotwy_w_obrazie'][name])
            scale=(S*740/260 if kind=='bok' else 218/21)
            box=(cut-np.tile(target,2))*scale+np.tile(anchor,2)
            dest=(round(sw*335/sh),335)
            ref=tile(ref0,cut,dest,True)
        images=[ref,*[tile(Image.open(path/(name+'.png')),box,ref.size) for path in (before,after)]]
        for j,im in enumerate(images):board.paste(im,(j*382+(382-im.width)//2,y))
    board.save(out/'Ola-I9-I10.png')
    # Measured trace on the unretouched small drawing.
    im=orig.crop(par['bok']['kadr_xyxy']).convert('RGB');zoom=6
    canvas=Image.new('RGB',(1040,605),PAPER);dr=ImageDraw.Draw(canvas)
    label(dr,13,8,'Tylna krawędź w rzucie 17°/4°',True)
    src=im.resize((im.width*zoom,im.height*zoom),Image.Resampling.NEAREST);canvas.paste(src,(20,68))
    for k,c in [('Ola','#f5f4ef'),('I9','#d78031'),('I10','#1cd4dd')]:
        rec=d['Ola'] if k=='Ola' else d[k]['17_4']
        pts=[(20+(r[2][0]+.5)*zoom,68+(r[0]+.5)*zoom)for r in rec['rows'] if 26<=r[0]<=46]
        dr.line(pts,c,2)
    label(dr,480,70,'Biały · źródło     Pomarańczowy · I9     Błękit · I10')
    label(dr,480,126,'Rząd     Ola         I9         I10       |błąd I9|    |błąd I10|',True)
    for i,h in enumerate([28,30,32,34,36,40,42,46]):
        j=int((h-26)*4);a,b,c=[r['rows'][j][2][0] for r in (d['Ola'],d['I9']['17_4'],d['I10']['17_4'])]
        label(dr,488,168+36*i,f'{h:2d}       {a:5.2f}      {b:5.2f}      {c:5.2f}          {abs(a-b):.2f}             {abs(a-c):.2f}')
    label(dr,480,493,'Współrzędne poziome w pikselach źródła (71 × 80 px).')
    label(dr,480,523,'Obrys CAD obejmuje tylko głowę. Tułów i ogon wyłączono')
    label(dr,480,547,'z pomiaru. Na planszy złożenia widać wszystkie części.')
    canvas.save(out/'Obrys-sklepienia.png')
    canvas=Image.new('RGB',(1264,1061),PAPER);dr=ImageDraw.Draw(canvas)
    label(dr,10,8,'Ruchoma głowa osobno i w kompletnym robocie · neutralne położenie',True)
    for i,(name,title) in enumerate([('front','Przód'),('skos-tof','Skos od ToF'),('skos-kamera','Skos od kamery'),('bok-nos-w-lewo','Profil od ToF'),('bok-nos-w-prawo','Profil od kamery'),('tyl','Tył'),('gora','Góra')]):
        col,row=i%4,i//4;x=6+col*315;y=43+row*496
        label(dr,x+3,y,title,True)
        for j,path in enumerate([out/'glowa'/(name+'.png'),after/('robot-'+name+'.png')]):
            pic=Image.open(path);pic.thumbnail((304,220));canvas.paste(pic,(x+(306-pic.width)//2,y+33+j*223))
    im=Image.open(after/'caly-kot.png');im.thumbnail((307,350));canvas.paste(im,(950,695))
    label(dr,954,554,'Cały kot · skos',True)
    canvas.save(out/'Glowa-i-robot.png')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
