"""Link nine prints to a single reopened cat, including the five unchanged from I11."""
from pathlib import Path
import numpy as np,json,hashlib,sys,zipfile
from xml.etree import ElementTree as ET
def sha(file):
    with open(file,'rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def run(base_model,oldread,native,read,desired,stl,output):
    donor=base_model.parent
    base=json.loads((donor/'komplet.json').read_text('utf8'));orient=json.loads((stl/'orientacje.json').read_text('utf8'))
    with zipfile.ZipFile(base_model) as a,zipfile.ZipFile(native) as b:
        assert set(a.namelist())==set(b.namelist()) and b.testzip() is None
        xml=ET.fromstring(a.read('Document.xml'))
        allowed=set()
        for n in orient:
            prop=xml.find(f".//ObjectData/Object[@name='{n}']//Property[@name='Mesh']")
            allowed.update(k.get('file') for k in prop.iter() if k.get('file'))
        allowed.update(['I10_Maska_kolor','I10_Potylica_kolor'])
        dif=[k for k in a.namelist() if a.read(k)!=b.read(k)]
        assert set(dif)<=allowed and len(dif)>=4
    records={}
    for n,prev in base['wydruki'].items():
        old=np.load(oldread/(n+'.npz'));new=np.load(read/(n+'.npz'))
        if n in orient:
            actual=new['v'][new['f']];a=np.load(desired/(n+'.npz'));expected=a['v'][a['f']]
            err=float(np.abs(actual-expected).max());assert err<.00012,(n,err)
            proof=orient[n];assert all(t['zamknieta'] and t['orientacja'] and t['skladowe']==1 and t['pary']==0 for t in (proof['native'],proof['STL']))
            assert max(proof['z_rezerwa_mm'])<256
            path='STL/'+n+'.stl';val=sha(stl/(n+'.stl'))
            records[n]=dict(STL=path,STL_SHA256=val,trojkaty=int(len(new['f'])),pary_native=0,pary_STL=0,max_roznica_mm_po_reopen=err)
        else:
            assert np.array_equal(old['v'],new['v']) and np.array_equal(old['f'],new['f'])
            path=prev['STL'];assert path.startswith('../11-') and sha(donor/path)==prev['STL_SHA256']
            records[n]=dict(STL=path,STL_SHA256=prev['STL_SHA256'],siatka_i_polozenie_jak_w_C=True)
    data={'FCStd_SHA256':sha(native),'zrodlo_C_SHA256':sha(base_model),'inne_pliki_dokumentu_identyczne':True,'rozne_wpisy_ZIP':dif,'wydruki':records}
    output.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    print(data['FCStd_SHA256'],dif,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:8]))
