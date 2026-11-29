"""Verify released arrays, physical finish on ear sections, and matched material spans."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image
def samples(image,y,x0,x1,scale):
    row=np.asarray(image.convert('RGB'),dtype=int)[y]
    rr=np.arange(len(row))
    mask=(row[:,0]-row[:,2]>11)&(row.mean(1)<150)&(rr>=x0-.5)&(rr<=x1+.5)
    pairs=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
    if not len(pairs):return None
    a,b=max(pairs,key=lambda p:p[1]-p[0])-.5
    return [round((v)*scale,3) for v in [x1-x0,b-a,max(0,a-x0),max(0,x1-b)]]
def run(base,world,finish,views,reference,out):
    pins=json.loads((base/'pliki.json').read_text(encoding='utf8'))['czesci']
    res={'geometria':{},'pas_w_rzucie':[],'malowanie_w_przekrojach':[]}
    for n,row in pins.items():
        p=world/(n+'.npz');a=np.load(p)
        for k,tag,typ in [('v','SHA256_wierzcholki_float32','<f4'),('f','SHA256_sciany_int32','<i4')]:
            if n not in ("Maska","Potylica"):
                assert hashlib.sha256(a[k].astype(typ).tobytes()).hexdigest()==row[tag],n
        res['geometria'][n]=hashlib.sha256(p.read_bytes()).hexdigest()
    for n in ['Potylica','Maska']:
        cols=np.load(finish/(n+'-barwy.npz'))['rgb'];warm=(cols==[77,64,51]).all(1)
        assert int(warm.sum())==json.loads((out.parent/'zapis.json').read_text(encoding='utf8'))[n]['po']
        if n=='Maska':continue
        geo=np.load(world/(n+'.npz'));tri=geo['v'][geo['f'][warm]].astype(float)
        for z in [263,283,303]:
            for side in [-1,1]:
                crosses=[]
                for a,b in [(0,1),(1,2),(2,0)]:
                    p,q=tri[:,a],tri[:,b];hit=((p[:,2]>z)!=(q[:,2]>z))&(side*p[:,1]>0)
                    p,q=p[hit],q[hit]
                    crosses.extend(side*(p[:,1]+(z-p[:,2])*(q[:,1]-p[:,1])/(q[:,2]-p[:,2])))
                res['malowanie_w_przekrojach'].append({'Z':z,'strona':side,'wewn_zewn_absY_mm':[min(crosses),max(crosses)]})
    ref=json.loads(reference.read_text(encoding='utf8'))
    for rec in ref['pomiary']:
        n=rec['widok'];side=rec['ucho']
        if rec['zrodlo']!='CAD' or n not in ('front','skos-tof'):continue
        source=next(i for i in ref['pomiary'] if (i['widok'],i['ucho'],i['zrodlo'])==(n,side,'Ola'))
        scale=ref['rejestracja_skala_dx_dy'][n][0]
        for old,ola in zip(rec['przekroje'],source['przekroje']):
            l,_,_,r=old['x'];y=old['y']
            row={'kamera':n,'ucho':side,'poziom':old['poziom'],'y_renderu':y,'Ola':[ola[k] for k in ['O','M','L','P']]}
            for folder,key in [(base/'widoki','I12'),(views,'I13')]:
                for prefix in ['','boczne-']:
                    row[key+prefix]=samples(Image.open(folder/(prefix+n+'.png')),y,l,r,scale)
            assert np.allclose(row['I12'],[old[k] for k in ['O','M','L','P']],atol=.01)
            res['pas_w_rzucie'].append(row)
    out.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
