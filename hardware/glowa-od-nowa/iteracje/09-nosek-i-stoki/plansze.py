"""Registered Ola views and photographs of the native renders, without local colour edits."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from stok import CENTER,TO_LOCAL
from mesh_core import readmesh

def run(pkg,base,new,out):
    original=Image.open(pkg/'referencja/oryginal-plansza.png').convert('RGB')
    before=pkg/'iteracje/08-gotowosc-montazu/widoki';after=out/'widoki'
    paper='#f4f1ea';ink='#23363c';muted='#545f61'
    strong=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',24)
    body=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    def tile(im,rect,size=(404,292),method=Image.Resampling.BICUBIC):
        return im.convert('RGB').transform(size,Image.Transform.EXTENT,tuple(rect),method)
    def view(folder,name):return Image.open(folder/(name+'.png'))
    def text(d,x,y,label,font=body):d.text((x,y),label,font=font,fill=ink)
    src=np.array([278.,118.,397.,204.]);off=np.array([244.38281647001497,23.90104764888096]*2)
    box=(src-off)/.27223556437297697
    board=Image.new('RGB',(1272,774),paper);d=ImageDraw.Draw(board)
    text(d,15,8,'Nosek i oba stoki w skosie planszy Oli',strong)
    text(d,15,43,'Wspólna skala według oczu i nosa. W obu wersjach CAD kamera i lampy mają te same położenia.')
    for j,label in enumerate(['Ola · duży lewy rysunek, str. 6','I8 · poprzednie osadzenie','I9 · nosek i gniazdo']):
        x=14+j*421;text(d,x,82,label,strong)
        if j:
            folder=[before,after][j-1]
            board.paste(tile(view(folder,'skos-tof'),box),(x,124))
            text(d,x,442,'Ta sama kamera · światło boczne')
            board.paste(tile(view(folder,'boczne-skos-tof'),box),(x,476))
        else:
            board.paste(tile(original,src,method=Image.Resampling.NEAREST),(x,124))
            text(d,x,442,'Ola · przód z tej samej planszy')
            rect=json.loads((pkg/'referencja/wymiary-glowy.json').read_text(encoding='utf-8-sig'))['rzuty']['front']['kadr_xyxy']
            im=original.crop(rect);im.thumbnail((400,290))
            factor=min(404/im.width,292/im.height)
            im=im.resize(tuple(int(a*factor)for a in im.size),Image.Resampling.NEAREST)
            board.paste(im,(x+(404-im.width)//2,476))
    board.save(out/'Ola-I8-I9.png')
    board=Image.new('RGB',(1232,1316),paper);d=ImageDraw.Draw(board)
    text(d,16,9,'Obie strony wkładki i ten sam przód w dwóch oświetleniach',strong)
    front=(263,383,497,584);tof=(193,375,427,576);cam=(333,375,567,576)
    for c,(name,reg,label) in enumerate([('front',front,'Przód'),('skos-tof',tof,'Strona ToF'),('skos-kamera',cam,'Strona kamery')]):
        for i,(folder,light,title) in enumerate([(before,'','I8 · neutralne'),(after,'','I9 · neutralne'),(before,'boczne-','I8 · boczne'),(after,'boczne-','I9 · boczne')]):
            x=14+c*407;y=55+i*312;text(d,x,y,label+'   '+title)
            im=tile(view(folder,light+name),reg,(320,275));board.paste(im,(x+36,y+29))
    board.save(out/'Oba-skosy-i-front.png')
    data=json.loads((out/'profil-i-normalne.json').read_text());fit=json.loads((out/'montaz.json').read_text())
    board=Image.new('RGB',(1264,477),paper);d=ImageDraw.Draw(board);text(d,12,7,'Dwa ścisłe profile i lekki skos planszy',strong)
    for j,(name,title,reg) in enumerate([('bok-nos-w-lewo','Nos w lewo',(110,337,413,611)),('bok-nos-w-prawo','Nos w prawo',(347,337,650,611)),('bok-planszy','Skos 17°/4°',(109,342,412,616))]):
        for i,folder in enumerate([before,after]):
            col=2*j+i;x=8+col*209;text(d,x,52,['I8','I9'][i]+' · '+title)
            board.paste(tile(view(folder,name),reg,(204,165)),(x,93))
    for j,key in enumerate(('I8','I9','Ola')):
        val=(data[key]['rzuty']['17_4'] if key!='Ola' else data[key])['GN_deg']
        text(d,20+j*412,280,key+' · '+f'{val:.2f}°',strong)
    text(d,20,339,'Kąt nasada–najbardziej wysunięty punkt osobnego nosa. Rejestracja pozostaje wspólna dla obu wersji CAD.')
    text(d,20,380,'Mały rysunek boczny pokazuje także dalsze ucho. Oba ścisłe profile pochodzą z geometrii CAD.')
    board.save(out/'Oba-profile.png')
    fig,axes=plt.subplots(2,2,figsize=(11.6,7.4),constrained_layout=True)
    colors={'I8':'#b56935','I9':'#12627a'}
    for label,folder in [('I8',base),('I9',new)]:
        for j,y in enumerate([-11.,11.]):
            s=data[label]['przekroje'][str(y)];z=np.array(s['Z']);use=(z>=174)&(z<=190)
            axes[0,j].plot(z[use],np.array(s['kat_deg'])[use],label=label,color=colors[label])
            axes[0,j].set(title=f'Bok grzbietu   Y = {y:g} mm',xlabel='Wysokość Z w złożeniu [mm]',ylabel='Kąt stycznej [°]')
        for n,style in [('Nos','-'),('Maska','--')]:
            m=readmesh(folder/(n+'.npz')).transform(TO_LOCAL)
            a=np.deg2rad(35);r=np.arange(3.5,22.,.08);xx=[]
            for v in r:
                h=m.ray_cast([-330,v*np.cos(a),CENTER+v*np.sin(a)],[-242,v*np.cos(a),CENTER+v*np.sin(a)])
                xx.append(h[0].position[0] if h else np.nan)
            xx=np.array(xx);xx[xx>-265]=np.nan
            axes[1,0].plot(r,xx,style,label=label+' · '+n,color=colors[label])
        obs=data[label]['normalne_w_rzucie']['skos-tof'];rows=[u['px'][1]for u in obs]
        for j,ls in enumerate(['--','-']):
            axes[1,1].plot(rows,[u['jasnosc_PNG'][j]for u in obs],ls,color=colors[label],
                label=label+(' · boczne' if j else ' · neutralne'))
    axes[1,0].set(title='Przekrój przy górnym boku wkładki, 35°',xlabel='Promień w płaszczyźnie gniazda [mm]',ylabel='Pierwsza powierzchnia w osi wsuwu X [mm]')
    axes[1,1].set(title='Rzeczywisty obraz   x = 340 px, od ToF',xlabel='Rząd obrazu [px]',ylabel='Jasność PNG [0–255]')
    for a in axes.flat:a.grid(alpha=.2);a.legend(fontsize=8)
    fig.savefig(out/'Przekroje-i-swiatlo.png',dpi=130);plt.close(fig)
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
