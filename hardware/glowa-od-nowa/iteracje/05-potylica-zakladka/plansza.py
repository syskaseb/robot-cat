from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def board(pkg,before,after,data,out):
    report=json.loads(data.read_text(encoding='utf8'))
    src=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    frame=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']['front']['kadr_xyxy']
    s=218/21;front=src.crop(frame)
    front=front.transform((760,740),Image.Transform.AFFINE,(1/s,0,30-380/s,0,1/s,39-425/s),Image.Resampling.NEAREST,fillcolor=front.getpixel((0,0)))
    paper=Image.new('RGB',(1392,1176),'#f7f5ef');d=ImageDraw.Draw(paper)
    def text(x,y,v,size,bold=False):
        font=ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if bold else '')+'.ttf',size)
        d.text((x,y),v,font=font,fill='#20363a')
    def paste(im,x,y,w,h):
        im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);paper.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
    text(18,8,'Dolny policzek i zakładka ruchomej potylicy',32,True)
    for i,title in enumerate(['Ola  ·  plansza „Wymiary”, s. 6','I4  ·  poprzednia zakładka','I5  ·  ukośne zakończenie pokrywy']):
        x=12+i*461;text(x,63,title,22,True)
        im=front if not i else Image.open((before if i==1 else after)/'front.png').convert('RGB')
        actual=im.copy();pen=ImageDraw.Draw(actual)
        for row in report['rzedy']:
            y=425+(row['v']-39)*s
            if i:
                rec=row['I4' if i==1 else 'I5']['Potylica']
                a=380-rec['plus_XY_mm'][1]*740/260;b=380-rec['minus_XY_mm'][1]*740/260
            else:a=380-109*row['Ola_E'];b=760-a
            for xx,inc in [(a,1),(b,-1)]:pen.line((xx,y,xx+inc*16,y),fill='#ffcb56',width=3)
        paste(actual.crop((70,165,690,681)),x,100,452,355)
        if not i:
            im=src.crop((250,82,421,222)).resize((525,453),Image.Resampling.NEAREST)
        else:
            area=(np.array([250,82,421,222])-np.tile([244.38281647,23.90104765],2))/.27223556437
            im=Image.open((before if i==1 else after)/'skos-tof.png').transform((525,453),Image.Transform.EXTENT,area,Image.Resampling.BICUBIC)
        paste(im,x,473,452,314)
    text(22,797,'Cztery przekroje potylicy',25,True)
    text(22,843,'Rząd       Ola / E       I4 / E       I5 / E      I5 [mm]',19,True)
    for j,r in enumerate(report['rzedy']):
        text(24,880+39*j,f"{r['v']:>2}            {r['Ola_E']:.3f}        {r['I4']['Potylica']['E']:.3f}       {r['I5']['Potylica']['E']:.3f}       {r['I5']['Potylica']['szerokosc_mm']:.1f}".replace('.',','),19)
    for k,(folder,name) in enumerate([(before,'I4'),(after,'I5')]):
        x=580+k*408;text(x,800,name+'  ·  skos od kamery',18,True)
        paste(Image.open(folder/'skos-kamera.png').crop((55,197,740,725)),x,834,392,239)
    text(20,1081,'Kreski wskazują brzegi ruchomej potylicy. Dalej w tle widać tuleję skrętu, stały kołnierz i barki.',20)
    text(20,1118,'E = rozstaw oczu. Na małym froncie źródłowym E = 21 ± 2 px. Oba modele mają ten sam kadr, światło i położenie.',18)
    paper.save(out)
if __name__=='__main__':board(*map(Path,sys.argv[1:6]))
