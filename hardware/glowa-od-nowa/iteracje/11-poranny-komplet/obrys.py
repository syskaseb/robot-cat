"""Measure the large page-six skew with a single eye/nose registration for both releases."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from pomiar_cienia import OFFSET,SCALE,shadow
X=[302,305,308,310,312,314,316]
def station(im,registered,threshold):
    im=np.array(im.convert('L'),dtype=float)
    result=[]
    for x in X:
        ys=np.arange(174,205)
        pt=np.stack((np.full_like(ys,x),ys)).astype(float)
        if registered:pt=(pt-OFFSET[:,None])/SCALE
        gray=map_coordinates(im,pt[::-1],order=1)
        found=np.flatnonzero((gray[:-1]>=threshold)&(gray[1:]>=threshold))
        result.append(int(ys[found[0]]) if len(found) else None)
    return result
def run(ref,old,new):
    result={'x':X,'kotwy_px':1,'skala':SCALE,'poczatek':OFFSET.tolist()}
    images=[('Ola',Image.open(ref),False)]
    for n,folder in [('I9',old),('I11',new)]:
        for light in ('','boczne-'):
            images.append((n+'/'+(light or 'neutralne'),Image.open(folder/(light+'skos-tof.png')),True))
    for n,im,reg in images:result[n]={str(th):station(im,reg,th) for th in (165,190,210)}
    return result
if __name__=='__main__':
    out=run(*map(Path,sys.argv[1:4]));print(json.dumps(out))
