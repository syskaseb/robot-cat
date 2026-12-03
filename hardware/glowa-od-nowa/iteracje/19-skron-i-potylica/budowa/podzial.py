"""Conforming edge subdivision on the original sheet where the deformed
long machining triangles would otherwise cut across a neighbouring face."""
import numpy as np,sys,json,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn

def intersections(v,f):
    hits=mr.findSelfCollidingTriangles(mn.meshFromFacesVerts(f.astype('i'),v.astype('f')))
    return np.array([[int(h.aFace),int(h.bFace)] for h in hits],int)
def refine(v,f,parents,edges):
    newpts=(v[edges[:,0]].astype(float)+v[edges[:,1]].astype(float))*.5
    num=len(v);mark={tuple(pair):i+num for i,pair in enumerate(edges.tolist())}
    # Search all neighbouring faces, including those outside the first pair.
    cand=np.flatnonzero(np.isin(f,edges).sum(axis=1)>=2);remove=[];new=[];ids=[]
    for h in cand:
        tri=f[h];m=[mark.get(tuple(sorted((int(i),int(j)))),-1) for i,j in zip(tri,np.roll(tri,-1))]
        cnt=sum(k>=0 for k in m)
        if not cnt:continue
        remove.append(h)
        if cnt==3:
            a,b,c=tri;ab,bc,ca=m;alltris=[(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]
        elif cnt==1:
            i=next(i for i in range(3) if m[i]>=0);a,b,c=np.roll(tri,-i);ab=m[i]
            alltris=[(a,ab,c),(ab,b,c)]
        else:
            i=next(i for i in range(3) if m[i]<0);a,b,c=np.roll(tri,-i);_,bc,ca=np.roll(m,-i)
            # Unsplit base a->b. Use the shorter diagonal of the quadrilateral.
            u=(v[b]+v[c])*.5;w=(v[a]+v[c])*.5
            alltris=[(ca,bc,c),(a,b,bc),(a,bc,ca)] if np.linalg.norm(v[a]-u)<np.linalg.norm(v[b]-w) else [(ca,bc,c),(a,b,ca),(ca,b,bc)]
        new.extend(alltris);ids.extend([parents[h]]*len(alltris))
    return np.vstack([v,newpts]),np.vstack([np.delete(f,remove,axis=0),np.array(new,'i')]),np.r_[np.delete(parents,remove),ids]
def rgba(src,n):
    with zipfile.ZipFile(src) as z:
        rt=ET.fromstring(z.read('Document.xml'));p=rt.find(f".//ObjectData/Object[@name='{n}']//Property[@name='Wykonczenie']")
        key=next(a.get('file')for a in p.iter() if a.get('file'));return np.frombuffer(z.read(key)[4:],dtype='u1').reshape(-1,4).copy()
def run(base,out,src,corrected):
    a=np.load(base/'Maska.npz');v=a['v'].astype(float);f=a['f'].copy();parents=np.arange(len(f));colors=rgba(src,'Maska')
    for loop in range(12):
        q=corrected(v).astype('f');h=intersections(q,f);print(loop,'triangles',len(f),'pairs',len(h),flush=True)
        if not len(h):break
        affected=f[np.unique(h)];edges=np.unique(np.sort(np.concatenate([affected[:,[0,1]],affected[:,[1,2]],affected[:,[2,0]]]),axis=1),axis=0)
        error=np.linalg.norm(corrected((v[edges[:,0]]+v[edges[:,1]])*.5).astype(float)-(q[edges[:,0]].astype(float)+q[edges[:,1]].astype(float))*.5,axis=1)
        selected=edges[error>max(.00012,.025*(.55**loop))]
        if not len(selected):break
        v,f,parents=refine(v,f,parents,selected)
    out.mkdir(exist_ok=True,parents=True);q=corrected(v).astype('f')
    np.savez_compressed(out/'Maska.npz',v=q,f=f);np.save(out/'Maska-rgba.npy',colors[parents]);np.savez_compressed(out.parent/'referencja-podzialu.npz',v=v.astype('f'),f=f,parents=parents)
