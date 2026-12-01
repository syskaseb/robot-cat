"""Continue the actual whisker-pad midline to the lower edge of the nose cap.
Fit the rounded transverse slope already present at the pad junction. Dimensions
in world millimetres. Neither the insert nor the posterior lock participates."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter1d
from mesh_core import readmesh
from geometria import ease

def run(mask,nose,out):
    obj=readmesh(mask);a=np.load(mask);v,f=a['v'],a['f']
    cap=np.load(nose)['v'];z0=float(cap[(cap[:,0]<-280.)&(abs(cap[:,1])<2.),2].min())
    width=np.arange(-3.3,3.301,.075);levels=np.arange(-.65,11.56,.105)
    measured=np.zeros((len(levels),len(width)))
    for i,d in enumerate(levels):
        for j,y in enumerate(width):
            hits=obj.ray_cast([-343.,y,z0-d],[-258.,y,z0-d])
            measured[i,j]=hits[0].position[0] if hits else -288.
    chart=RectBivariateSpline(levels,width,measured)
    # Measured reference four sections through the accepted junction of the padding.
    station=np.arange(.12,1.66,.08);junction=[]
    for d in [8.25,8.55,8.85,9.15]:
        junction.append(chart.ev(d,0)-.5*(chart.ev(d,station)+chart.ev(d,-station)))
    observed=np.median(junction,axis=0)
    def errors(params):
        slope,r=params
        return slope*(np.hypot(station,r)-r)-observed
    slope,r=least_squares(errors,[.81,.20],bounds=([.40,.10],[1.40,.48])).x
    # Position the two flanks at the mean skin section 1.28 mm from the midline.
    # Limit the maximum retreat by distributing some rounding over both shoulders.
    anchor=1.28
    mean=.5*(chart.ev(levels,np.full_like(levels,anchor))+chart.ev(levels,np.full_like(levels,-anchor)))
    mean=gaussian_filter1d(mean,5.5,mode='nearest')
    def target(p):
        x,y,z=p.T;d=z0-z;u=np.clip(d,levels[0],levels[-1])
        old=chart.ev(u,np.clip(y,width[0],width[-1]))
        back=np.interp(u,levels,mean)
        wanted=back+.95*slope*(np.hypot(anchor,r)-np.hypot(y,r))
        # A smooth run-out meets the native section after the two pads separate.
        w=ease((2.65-abs(y))/.95)*ease((9.40-d)/2.10)*ease((d+.42)/.55)
        w*=ease((1.05-abs(x-old))/.64)
        return w,wanted-x
    vv=v.copy();ff=f
    w,dx=target(vv);adjust=w*dx;vv[:,0]+=adjust.astype('f')
    print('fit slope/radius',slope,r,'max in/out',adjust.max(),adjust.min(),'moved',np.count_nonzero(abs(adjust)>1.e-6),flush=True)
    np.savez_compressed(out,v=vv,f=ff)
if __name__=='__main__':
    import sys
    run(*map(Path,sys.argv[1:4]))
