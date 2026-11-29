from pathlib import Path
import sys,zipfile,hashlib,json
from xml.etree import ElementTree as ET
import numpy as np
from nowe_uszy import tables
from head_profiles import wz
from granica import split
PIN='1ca949a0f1fe154efa86ee5cef707f78b32c7d6f6fc8b2cf0f2f732abe378575'
def run(base,world,out):
    out.mkdir(exist_ok=True,parents=True)
    assert hashlib.sha256(base.read_bytes()).hexdigest()==PIN
    with zipfile.ZipFile(base) as src:
        doc=ET.fromstring(src.read('Document.xml'))
        pins=json.loads((base.parent/'pliki.json').read_text(encoding='utf8'))['czesci']
        for name in ['Maska','Potylica']:
            mesh=np.load(world/(name+'.npz'));v,f=mesh['v'],mesh['f']
            for data,tag,tp in [(v,'wierzcholki','<f4'),(f,'sciany','<i4')]:
                assert hashlib.sha256(data.astype(tp).tobytes()).hexdigest()==pins[name]['SHA256_'+tag+('_float32' if tag=='wierzcholki' else '_int32')]
            tag=doc.find(f".//ObjectData/Object[@name='{name}']//Property[@name='Wykonczenie']/ColorList")
            col=np.frombuffer(src.read(tag.get('file'))[4:],np.uint8).reshape(-1,4)
            warm=(col==[255,51,64,77]).all(1)
            x,y,z=v.astype(float).T
            outer,inner=[np.interp(z,a[:,1],a[:,0]) for a in tables()[:2]]
            u=(abs(y)-(outer+inner)/2)/np.maximum(.5*(outer-inner),.2)
            phase=(z-218)/(float(wz(7.5))-218)
            half=.734*np.sqrt(np.maximum(0,1-((phase-.58)/.326)**2))
            # Keep the lateral bound. Set the medial paint bound back by 40% of its local semiwidth.
            vv,ff,c,parent,err=split(v,f,warm,u+.02+.60*half)
            np.savez_compressed(out/(name+'.npz'),v=vv,f=ff,warm=c,parent=parent,max_error=err)
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
