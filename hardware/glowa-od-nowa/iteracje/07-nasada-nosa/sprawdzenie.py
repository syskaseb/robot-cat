"""Check the archive delta, exported print, visible contour and mirrored side frames."""
from pathlib import Path
import hashlib,json,sys,zipfile
import numpy as np,trimesh
from PIL import Image
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def contour(path,mirrored):
    im=np.asarray(Image.open(path).convert('RGB'),dtype=float)
    if mirrored:im=im[:,::-1]
    delta=np.linalg.norm(im-im[0,0],axis=2)
    rows=[]
    for y in range(407,456):
        row=delta[y];idx=np.flatnonzero(row[195:330]>32)
        if not len(idx):continue
        i=int(idx[0]+195);cross=i-1+(32-row[i-1])/(row[i]-row[i-1])
        rows.append([y,round(float(cross),3)])
    return rows
def run(prev,base,new,trial,out):
    model=out/'Glowa-Oli-I7.FCStd';src=prev/'Glowa-Oli-I6.FCStd'
    with zipfile.ZipFile(src) as a,zipfile.ZipFile(model) as b:
        assert a.namelist()==b.namelist() and b.testzip() is None
        diff=[k for k in b.namelist() if a.read(k)!=b.read(k)]
    assert len(diff)==1 and diff[0].endswith('.bms')
    n=np.load(new/'Maska.npz');t=np.load(trial/'Maska.npz')
    assert np.array_equal(n['v'],t['v']) and np.array_equal(n['f'],t['f'])
    fixed=[]
    for p in base.glob('*.npz'):
        if p.stem=='Maska':continue
        a=np.load(p);b=np.load(new/p.name)
        assert np.array_equal(a['v'],b['v']) and np.array_equal(a['f'],b['f']);fixed.append(p.stem)
    mesh=trimesh.load_mesh(out/'STL/Maska.stl',process=True)
    pairs=mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(mesh.faces.astype('i'),mesh.vertices.astype('f')))
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count==1 and len(pairs)==0
    d={'sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'zmienione_wpisy':diff,'pozostale_wydruki_identyczne':sorted(fixed),'STL':{'zamknieta':True,'skladowe':1,'pary_przeciec':len(pairs)},'kontur':{}}
    for label,folder in [('I6',prev/'widoki'),('I7',out/'widoki')]:
        l,r=[contour(folder/(n+'.png'),j==1)for j,n in enumerate(('bok-nos-w-lewo','bok-nos-w-prawo'))]
        assert l and [a[0] for a in l]==[a[0]for a in r]
        d['kontur'][label]={'nos_w_lewo':l,'odbity_przeciwny':r,'maks_roznica_px':float(np.max(np.abs(np.array(l)[:,1]-np.array(r)[:,1])))}
    read=json.loads((new/'odczyt.json').read_text());read['pliki_dokumentow']=[model.name]
    (out/'odczyt.json').write_text(json.dumps(read,indent=1),encoding='utf8')
    (out/'sprawdzenie.json').write_text(json.dumps(d,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
