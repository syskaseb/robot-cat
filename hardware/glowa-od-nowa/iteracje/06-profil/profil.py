"""Horizontal intersections of the actual projected triangle silhouettes; coordinates in source pixels."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image
S=3.9516702203269367
NAMES=('Maska','Nos','Potylica','Oko_Cam','Oko_ToF')
ROWS=np.arange(26.,61.001,.25)
def frame(a,p):
    a,p=np.radians([a,p]);u=np.array([np.cos(a),-np.sin(a),0]);d=np.array([-np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    return np.array([u,-np.cross(d,u)])
def parts(src,base):
    result={}
    for n in NAMES:
        path=src/(n+'.npz')
        with np.load(path if path.exists() else base/path.name) as f:result[n]=(f['v'].astype(float),f['f'])
    return result
def measure(ms,a,p,anchor=None):
    B=frame(a,p); # independent old registration at the construction axis of the actual near ring
    if anchor is None:anchor=np.array([22.798,40.905]) if a==0 else np.array([22.956,40.968])
    allseg=[];nose=None
    for n,(v,f) in ms.items():
        uv=(v-[-255.85,-40,190])@B.T/S+anchor
        if n=='Nos':nose=uv[uv[:,0].argmin()].tolist()
        tri=uv[f];aa=tri[:,1]-tri[:,0];bb=tri[:,2]-tri[:,0]
        ff=f[(aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0])>0]
        edges=np.sort(np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1)
        e,c=np.unique(edges,axis=0,return_counts=True);e=e[c==1]
        allseg.append((n,uv[e],v[e]))
    rows=[]
    for h in ROWS:
        pool=[]
        for n,s,t in allseg:
            hit=(s[:,0,1]>h)!=(s[:,1,1]>h)
            if not hit.any():continue
            seg=s[hit];tri=t[hit];alpha=(h-seg[:,0,1])/(seg[:,1,1]-seg[:,0,1]);x=seg[:,0,0]+alpha*(seg[:,1,0]-seg[:,0,0])
            for i in (x.argmin(),x.argmax()):pool.append((float(x[i]),n,np.round(tri[i,0]+alpha[i]*(tri[i,1]-tri[i,0]),3).tolist()))
        rows.append([h,min(pool),max(pool)])
    return records(rows,nose)
def records(r,nose):
    y=np.array([x[0]for x in r]);u=np.array([x[1][0] for x in r]);fits=[]
    for lo,hi in ((30,35),(36,40),(44,47),(52,57)):
        k=(y>=lo)&(y<=hi);fits.append(np.polyfit(y[k],u[k],1))
    a,b=fits[1:3];gy=(b[1]-a[1])/(a[0]-b[0]);g=[np.polyval(a,gy),gy]
    angle=np.degrees(np.arctan2(nose[1]-gy,g[0]-nose[0]))
    row=min(r,key=lambda t:abs(t[0]-42))
    return dict(rows=r,G=g,N=nose,GN_deg=angle,glebokosc42=row[2][0]-row[1][0],styczne_deg=[float(np.degrees(np.arctan2(1,abs(f[0])))) for f in fits])
def reference(pkg,threshold=125):
    im=np.asarray(Image.open(pkg/'referencja/oryginal-plansza.png').convert('L').crop((959,75,1030,155)),float)
    rows=[]
    for y in range(26,62):
        l=im[y];idx=np.where(l<threshold)[0];i=idx[0];j=idx[-1]
        def cross(a,b):return a+(threshold-l[a])/(l[b]-l[a])*(b-a)
        rows.append([y,[cross(i-1,i)],[cross(j,j+1) if j<70 else j]])
    ys=np.array([r[0]for r in rows]);rr=[[y,[np.interp(y,ys,[r[1][0]for r in rows])],[np.interp(y,ys,[r[2][0]for r in rows])]]for y in ROWS]
    point=min((r[1][0],r[0])for r in rr if 46<=r[0]<=53)
    return records(rr,list(point))
def run(pkg,base,src,out):
    m=parts(src,base);data={'Ola':reference(pkg),'bok':measure(m,0,0),'skos':measure(m,17,4)}
    out.write_text(json.dumps(data,indent=1),encoding='utf8')
    for tag,r in data.items():
        print(tag,[(k,np.round(r[k],2).tolist())for k in ('G','N','GN_deg','glebokosc42','styczne_deg')])
        if tag=='skos':print([(y,l,h)for y,l,h in r['rows']if y in (28,32,36,40,42,44,46,48,50,53,56,59)])
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
