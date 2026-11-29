"""Photometric trace in the unaltered 3/4 source registration. All positions are original pixels."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d

def measure(ola,before,after,out):
    scale=.27223556437297697;offset=np.array([244.38281647001497,23.90104764888096])
    v=np.arange(161.,180.,.1)
    def sample(im,u,s,o):
        a=np.asarray(im.convert('L'),float)
        vals=map_coordinates(a,np.array([(v-o[1])/s,(np.full_like(v,u)-o[0])/s]),order=1)
        return gaussian_filter1d(vals,4)
    rows=[]
    for u in (347.,352.,357.,362.):
        ref=sample(Image.open(ola),u,1,[0,0])
        roi=(v>166)&(v<175)
        target=v[roi][np.argmin(np.gradient(ref,v)[roi])]
        row={'x':u,'Ola_najmocniejsze_przyciemnienie_y':round(target,2)}
        for name,p in [('I3',before),('I4',after)]:
            lateral=sample(Image.open(p/'boczne-skos-tof.png'),u,scale,offset)
            neutral=sample(Image.open(p/'skos-tof.png'),u,scale,offset)
            domain=(v>=167)&(v<=178)
            peak=v[domain][np.argmax(lateral[domain])]
            # Neutral illumination gives a broad fall rather than a distinct line.
            half=(np.interp(164,v,neutral)+np.interp(178,v,neutral))/2
            mid=v[domain][np.argmin(abs(neutral[domain]-half))]
            row[name]={'boczne_szczyt_dolnego_refleksu_y':round(peak,2),'neutralne_polowa_spadku_y':round(mid,2)}
        rows.append(row)
    out.write_text(json.dumps(rows,indent=2),encoding='utf8');print(rows)
if __name__=='__main__':measure(*map(Path,sys.argv[1:5]))
