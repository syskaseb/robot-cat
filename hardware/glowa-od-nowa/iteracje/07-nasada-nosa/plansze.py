"""Source comparison and true reflected side cameras; all crops are common to I6 and I7."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
from profil import S
PAPER='#f5f2ec';INK='#26343a'
def run(pkg,before,out):
    src=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    side=src.crop((959,75,1030,155))
    metrics=json.loads((out/'profil.json').read_text())
    scene=json.loads((out/'widoki/scena.json').read_text())
    reg=json.loads((pkg/'iteracje/06-profil/rejestracja-I6.json').read_text())
    font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',21)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
    def tile(im,size,box,mirror=False):
        if mirror:im=ImageOps.mirror(im)
        return im.convert('RGB').transform(size,Image.Transform.EXTENT,tuple(box),Image.Resampling.BICUBIC)
    def open_view(folder,n):return Image.open(folder/(n+'.png')).convert('RGB')
    board=Image.new('RGB',(1224,966),PAPER);d=ImageDraw.Draw(board)
    def title(x,y,s):d.text((x,y),s,font=font,fill=INK)
    title(12,6,'Nasada nosa · bok z planszy i właściwe kamery CAD')
    rect=np.array([2.,29.,37.,55.]);size=(392,291)
    origin=np.asarray(scene['kotwy_w_obrazie']['bok-planszy'])
    anchor=np.asarray(reg['17_4']['kotwa'])
    cad_box=(rect-np.tile(anchor,2))*S*740/260+np.tile(origin,2)
    for j,(name,folder) in enumerate([('Ola · rysunek boczny',None),('I6 · skos 17°/4°',before),('I7 · skos 17°/4°',out/'widoki')]):
        x=j*405+10;d.text((x,46),name,font=small,fill=INK)
        im=tile(side,size,rect) if folder is None else tile(open_view(folder,'bok-planszy'),size,cad_box)
        board.paste(im,(x,72))
    for i,(name,caption) in enumerate([('bok-nos-w-lewo','Lewy profil'),('bok-nos-w-prawo','Prawy profil · w odbiciu')]):
        y=381+211*i
        d.text((12,y+31),caption,font=font,fill=INK);d.text((12,y+67),'Okolica (257, 433 px)',font=small,fill=INK)
        for j,folder in enumerate((before,out/'widoki')):
            x=(j+1)*405+10
            im=tile(open_view(folder,name),(390,178),(217,402,303,441.25),i==1)
            board.paste(im,(x,y));d.text((x,y+181),'I6' if j==0 else 'I7',font=small,fill=INK)
    # Same stored cross sections for both curves.
    x0,x1=168,1192;y0,y1=821,935
    for theta in [30,45,60]:
        yy=y1-(theta-20)/50*(y1-y0);d.line((x0,yy,x1,yy),fill='#c5ccc8')
        d.text((117,yy-11),str(theta)+'°',font=small,fill=INK)
    for tag,col in [('I6','#c77632'),('I7','#126f8e')]:
        row=metrics[tag]['przekroje']['0'];z=np.array(row['Z']);t=np.array(row['styczna_deg'])
        ix=(z>=175)&(z<=195)
        pts=np.column_stack([x0+(z[ix]-175)/20*(x1-x0),y1-(t[ix]-20)/50*(y1-y0)])
        d.line(list(map(tuple,pts)),fill=col,width=3);d.text((14,843+(tag=='I7')*31),tag,font=font,fill=col)
    for h in (175,180,185,190,195):d.text((x0+(h-175)/20*(x1-x0)-20,938),str(h),font=small,fill=INK)
    d.text((174,797),'Kąt stycznej w przekroju środkowym względem poziomu · wysokość Z w mm',font=small,fill=INK)
    board.save(out/'Ola-I6-I7-nasada.png')
    b=Image.new('RGB',(1220,978),PAPER);d=ImageDraw.Draw(b)
    title=lambda x,y,s:d.text((x,y),s,font=font,fill=INK)
    title(12,8,'Osadzenie nosa i obie optyki · neutralne oraz boczne światło')
    area=np.array([278.,116.,398.,205.]);offset=np.array([244.38281647,23.90104765]);box=(area-np.tile(offset,2))/.27223556437297697
    b.paste(src.crop(tuple(area)).resize((357,265),Image.Resampling.NEAREST),(12,68));d.text((12,43),'Ola · duży rysunek ze strony 6',font=small,fill=INK)
    d.text((12,373),'I7 · na wprost, z poziomu oczu',font=small,fill=INK)
    b.paste(tile(open_view(out/'widoki','front'),(357,265),(176,302,585,606)),(12,400))
    d.multiline_text((12,707),'W obu skosach światło pada\nz tej samej strony złożenia.\nPrzeciwny skos pokazuje drugą\noprawę i jej rzeczywisty moduł.',font=small,fill=INK,spacing=6)
    for j,(label,folder) in enumerate([('I6',before),('I7',out/'widoki')]):
        for i,name in enumerate(['skos-tof','boczne-skos-tof','skos-kamera','boczne-skos-kamera']):
            x=392+411*j;y=42+230*i
            img=open_view(folder,name);rect=box.copy()
            if 'kamera' in name:rect[[0,2]]=img.width-rect[[2,0]]
            d.text((x,y),label+' · '+('kamera' if 'kamera' in name else 'ToF')+' · '+('boczne' if 'boczne' in name else 'neutralne'),font=small,fill=INK)
            b.paste(tile(img,(272,202),rect),(x,y+25))
    b.save(out/'Ola-I6-I7-skosy.png')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
