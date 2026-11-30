"""Projected pinna tangents and rear envelope at fixed camera rows, retaining both chord endpoints."""
from pathlib import Path
import numpy as np,json,sys
FC=np.array([-228.,0.,209.]);PP=740/260
def cut(v,f,row):
    lo=v[:,1][f].min(1);hi=v[:,1][f].max(1)
    tri=v[f[(lo<=row)&(hi>row)]];line=[]
    for i,j in [(0,1),(1,2),(2,0)]:
        a,b=tri[:,i],tri[:,j];hit=(a[:,1]>row)!=(b[:,1]>row)
        a,b=a[hit],b[hit];line.extend(a+(b-a)*((row-a[:,1])/(b[:,1]-a[:,1]))[:,None])
    return np.array(line)
def run(arr,out):
    a=np.load(arr/'Potylica.npz');v=a['v'].astype(float);f=a['f']
    res={}
    for side in [-1,1]:
        ff=f[np.all(side*v[f,1]>0,axis=1)&(v[f,2].max(1)>200)]
        data={}
        for n,view in [('front',[-1,0,0]),('skos',[-.8,-.58,.155]),('profil',[0,-1,0])]:
            d=np.array(view)/np.linalg.norm(view);h=np.cross([0,0,1],d);h/=np.linalg.norm(h);up=np.cross(d,h)
            uv=(v-FC)@np.stack([h,-up]).T*PP+[380,370]
            y0,y1=(104,191) if n=='front' else ((103,192) if side<0 else (53,174)) if n=='skos' else (100,200)
            body=v[ff,2].min(1)>242
            vs=np.arange(y0,y1+1,2)
            # The same rows and separate physical ear on both sides.
            def bounds(y):
                q=cut(uv,ff[body],y);return [min(q[:,0]),max(q[:,0])]
            edges=np.array([bounds(y) for y in vs])
            tangent=np.degrees(np.arctan(np.polyfit(vs,edges,1)[0]))
            data[n]={'rzedy':[y0,y1],'stoki_stopnie':tangent.tolist(),'rozwarcie_stopnie':float(abs(np.diff(tangent)[0]))}
        q=v[:,[0,2,1]].copy()
        rows=np.arange(265,366)
        loc=[]
        for row in rows:
            line=cut(q,ff,209+(370-row)/PP)
            # Keep the skull in the global reading; report a second sample on the pinna itself.
            ear=line[abs(line[:,2])>32];loc.append([line[line[:,0].argmax()].tolist(),ear[ear[:,0].argmax()].tolist()])
        for ix,label in enumerate(('tyl_calej_polowy','tyl_muszli')):
            x=np.array([s[ix][0] for s in loc]);gap=x-np.interp(rows,[265,365],x[[0,-1]])
            data[label]={'poczatek_koniec_X_mm':x[[0,-1]].tolist(),'odstep_w_rzedzie325_mm':float(gap[60]),'maks_odstep_mm':float(gap.max()),'rzad_maks':int(rows[gap.argmax()]),'XYZ_maks':np.array(loc[gap.argmax()][ix])[[0,2,1]].tolist(),'najtwardszy_powrot_X':float(x.max()),'rzad_szczytu':int(rows[x.argmax()]),'przebieg_X_co_5px':x[::5].tolist(),'stoki_stopnie_co_5px':np.degrees(np.arctan(np.diff(x[::5])*PP/5)).tolist()}
        res[str(side)]=data
    out.write_text(json.dumps(res,indent=1),encoding='utf8')
    print(out,res['-1']['tyl_muszli']['maks_odstep_mm'],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
