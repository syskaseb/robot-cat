"""Comparison at fixed eye registration using the original unretouched page and native views."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
def run(ref,data,old,new,out):
    page=Image.open(ref).convert('RGB');reg=json.loads(data.read_text(encoding='utf8'))['rejestracja_skala_dx_dy']
    board=Image.new('RGB',(1152,940),'#f2efeb');draw=ImageDraw.Draw(board)
    font=lambda size:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size)
    draw.text((12,6),'Muszle uszu w skosie i z przodu',fill='#232322',font=font(25))
    for i,(kind,title,box) in enumerate([('skos-tof','Duży skos',(205,8,712,266)),('front','Przód',(80,23,680,267)),('skos-tof','Bliższe ucho',(483,52,699,255))]):
        scale,dx,dy=reg[kind]
        aligned=page.transform((760,740),Image.Transform.AFFINE,(scale,0,dx,0,scale,dy),Image.Resampling.NEAREST)
        for j,(im,lab) in enumerate([(aligned,'Ola · plansza, str. 6'),(Image.open(old/(kind+'.png')),'I12'),(Image.open(new/(kind+'.png')),'I13')]):
            cut=im.crop(box);ratio=min(372/cut.width,235/cut.height)
            cut=cut.resize((round(cut.width*ratio),round(cut.height*ratio)),Image.Resampling.NEAREST if j==0 else Image.Resampling.LANCZOS)
            x=384*j;y=47+i*283
            draw.text((x+9,y),title+' · '+lab,font=font(18),fill='#292826')
            board.paste(cut,(x+(384-cut.width)//2,y+28+(235-cut.height)//2))
    draw.text((12,904),'Jedna skala w każdym rzędzie. U Oli ciemne obrzeże obejmuje także cień.',font=font(17),fill='#383735')
    board.save(out)
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
