"""Contact sheets from reopened native assemblies, using the established page-six registration."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
from pomiar_cienia import SCALE,OFFSET
def font(n):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',n)
def tile(im,xy,label,canvas):
    x,y,w,h=xy
    draw=ImageDraw.Draw(canvas)
    draw.text((x+6,y+1),label,font=font(18),fill='#202225')
    im=im.convert('RGB');im.thumbnail((w-8,h-30),Image.Resampling.LANCZOS)
    canvas.paste(im,(x+(w-im.width)//2,y+28+(h-30-im.height)//2))
def run(root,old,new,out):
    ref=Image.open(root/'referencja/oryginal-plansza.png').convert('RGB')
    source=ref.transform((760,740),Image.Transform.AFFINE,(SCALE,0,OFFSET[0],0,SCALE,OFFSET[1]),Image.Resampling.NEAREST)
    def pic(path,name):return Image.open(path/(name+'.png')).convert('RGB')
    board=Image.new('RGB',(1120,756),'#efece7')
    for i,(im,title) in enumerate([(source,'Ola · duży lewy rysunek, str. 6'),(pic(old,'skos-tof'),'I11 · skos od ToF'),(pic(new,'skos-tof'),'I12 · skos od ToF'),(pic(new,'front'),'I12 · przód'),(pic(new,'skos-kamera'),'I12 · skos od kamery'),(pic(new,'bok-nos-w-lewo'),'I12 · profil')]):
        tile(im,(i%3*373,i//3*378,373,378),title,board)
    board.save(out/'Ola-I11-I12.png')
    crops={'front':(167,373,594,633),'skos-tof':(180,386,600,645),'skos-kamera':(160,386,580,645),'bok-nos-w-lewo':(145,401,570,649)}
    labels=['przód','od ToF','od kamery','profil']
    canvas=Image.new('RGB',(4*308,4*220),'#efece7')
    for row,(d,rev,light) in enumerate([(old,'I11',''),(new,'I12',''),(old,'I11','boczne-'),(new,'I12','boczne-')]):
        for col,((n,box),label) in enumerate(zip(crops.items(),labels)):
            if light and col==3:continue
            tile(pic(d,light+n).crop(box),(col*308,row*220,308,220),rev+' · '+label+(' · boczne' if light else ''),canvas)
    canvas.save(out/'Policzki-dwa-swiatla.png')
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
