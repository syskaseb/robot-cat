"""Three-point registration from the two optical openings and the lower nose."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def board(pkg,before,after,out):
    ola=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    scale=.27223556437297697
    off=np.array([244.38281647001497,23.90104764888096])
    area=np.array([280.,112.,399.,206.])
    size=(435,344)
    canvas=Image.new('RGB',(1340,798),'#f5f3ef')
    d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',21)
    sm=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
    for j,(label,where) in enumerate([('Ola · strona 6',None),('I3 · przed zmianą',before),('I4 · oczodół i bok nosa',after)]):
        x=10+444*j
        d.text((x,9),label,font=font,fill='#273435')
        for i,n in enumerate(['skos-tof','boczne-skos-tof']):
            y=44+370*i
            if where:
                im=Image.open(where/(n+'.png')).convert('RGB')
                im=im.transform(size,Image.Transform.EXTENT,tuple((area-np.tile(off,2))/scale),Image.Resampling.BICUBIC)
            else:im=ola.crop(tuple(area)).resize(size,Image.Resampling.NEAREST)
            canvas.paste(im,(x,y))
            d.text((x,y+344),('Źródłowy skos' if where is None else ('Neutralne' if i==0 else 'Boczne')),font=sm,fill='#344')
    canvas.save(out)
if __name__=='__main__':board(*map(Path,sys.argv[1:5]))
