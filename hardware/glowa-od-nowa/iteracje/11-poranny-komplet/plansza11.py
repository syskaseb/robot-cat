"""Contact sheets from the released opaque renders, with fixed crops in the original page frame."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np,json,sys
from pomiar_cienia import SCALE,OFFSET
def font(size,bold=False):
    for name in (('segoeuib.ttf' if bold else 'segoeui.ttf'),'DejaVuSans.ttf'):
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default()
def board(pkg,old,out):
    source=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    views=out/'widoki';metrics=json.loads((out/'pomiary.json').read_text(encoding='utf8'))
    paper='#f3f0eb';ink='#282b2b'
    def im(folder,n):return Image.open(folder/(n+'.png')).convert('RGB')
    def tile(canvas,image,x,y,w,h,label):
        draw=ImageDraw.Draw(canvas);draw.text((x+6,y+2),label,font=font(20),fill=ink)
        image=image.copy();image.thumbnail((w-8,h-33),Image.Resampling.LANCZOS)
        canvas.paste(image,(x+(w-image.width)//2,y+31+(h-32-image.height)//2))
    canvas=Image.new('RGB',(1320,1110),paper);draw=ImageDraw.Draw(canvas)
    draw.text((20,12),'Głowa I11 w złożeniu',font=font(31,True),fill=ink)
    face=source.transform((760,740),Image.Transform.AFFINE,(SCALE,0,OFFSET[0],0,SCALE,OFFSET[1]),Image.Resampling.NEAREST)
    tile(canvas,face,5,58,435,348,'Ola · duży rysunek ze str. 6')
    tile(canvas,im(views,'skos-tof'),440,58,435,348,'I11 · od strony ToF')
    tile(canvas,im(views,'skos-kamera'),875,58,435,348,'I11 · od strony kamery')
    tile(canvas,im(views,'front'),5,411,435,345,'Przód')
    tile(canvas,im(views,'bok-nos-w-lewo'),440,411,435,345,'Profil · nos w lewo')
    tile(canvas,im(views,'kark'),875,411,435,345,'Tył z szyją')
    tile(canvas,source.crop((273,14,733,510)),5,757,575,344,'Ola · cały robot na planszy')
    tile(canvas,im(views,'caly-kot'),580,757,730,344,'I11 · cały robot w pozycji neutralnej')
    canvas.save(out/'Ola-i-I11.png')
    crop=np.array((295,161,357,205));box=tuple(np.rint((crop-np.tile(OFFSET,2))/SCALE).astype(int))
    sheet=Image.new('RGB',(1320,778),paper);d=ImageDraw.Draw(sheet)
    d.text((18,10),'Poduszki i broda w skali planszy Oli',font=font(30,True),fill=ink)
    def closeup(img,src,label,col,row,points=None):
        xy=(col*330+5,58+row*324);x,y=xy
        a=img.crop(tuple(crop) if src else box).resize((318,226),Image.Resampling.NEAREST)
        d.text((x+2,y),label,font=font(19),fill=ink)
        if points is not None:
            ad=ImageDraw.Draw(a)
            for u,v in zip(metrics['obrys']['x'],points):
                px=(u-crop[0]+.5)*a.width/(crop[2]-crop[0]);py=(v-crop[1]+.5)*a.height/(crop[3]-crop[1])
                ad.line((px,py+2,px,py+10),fill='#24959c',width=2)
        sheet.paste(a,(x,y+32))
    closeup(source,True,'Ola · rysunek',0,0)
    closeup(im(old,'skos-tof'),False,'I9 · neutralne',1,0)
    closeup(im(views,'skos-tof'),False,'I11 · neutralne',2,0)
    closeup(im(views,'boczne-skos-tof'),False,'I11 · boczne',3,0)
    for i,(n,im0,src) in enumerate([('Ola',source,True),('I9/neutralne',im(old,'skos-tof'),False),('I11/neutralne',im(views,'skos-tof'),False)]):
        vals=metrics['obrys'][n]['190']
        closeup(im0,src,n.replace('/',' · '),i,1,vals)
        d.text((i*330+12,650),'y   '+'  '.join(map(str,vals)),font=font(16),fill=ink)
    ix=im(views,'front').crop((237,481,523,648))
    tile(sheet,ix,995,382,316,270,'I11 · przód')
    d.text((16,713),'x planszy   302   305   308   310   312   314   316 px      •      próg 190/255      •      rejestracja około ±1 px',font=font(21),fill=ink)
    sheet.save(out/'Poduszki-pomiary.png')
if __name__=='__main__':board(*map(Path,sys.argv[1:4]))
