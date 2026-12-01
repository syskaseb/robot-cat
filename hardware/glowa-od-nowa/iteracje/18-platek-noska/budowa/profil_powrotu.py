"""Front return fitted to the actual cheek tangent and the lower contour of the new cap."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from podparcie_skrzydelek import first,bottom
from geometria import ease

def sections(mask,old_edge,new_edge,seat):
    widths=np.linspace(-11.56,11.56,251)
    root=np.array([bottom(old_edge,y) for y in widths])
    lip=np.array([bottom(new_edge,y) for y in widths])
    ref=np.minimum(root-1.42,lip-.46)
    px=np.array([first(mask,y,z) for y,z in zip(widths,ref)])
    sample=np.array([first(mask,y,z-.55) for y,z in zip(widths,ref)])
    px=gaussian_filter1d(px,4,mode='nearest')
    slope=gaussian_filter1d(np.clip((px-sample)/.55,-.9,1.30),5,mode='nearest')
    def sheet(y,z):
        anchor=np.interp(y,widths,ref);h=z-anchor
        x=np.interp(y,widths,px);slope_y=np.interp(y,widths,slope)
        soft=x+slope_y*h+.030*np.maximum(0.,h)**2
        if h>=0:return soft
        raw=first(mask,y,z)
        weight=ease(1+h/1.05)
        return raw+weight*(soft-raw)
    addition=[];cut=[]
    for i,y in enumerate(widths):
        z0=root[i];hi=lip[i];lo=min(ref[i]-1.60,hi-2.2)
        lo-=2.2*np.exp(-.5*(y/1.8)**2)
        upper=max(z0+1.05,hi+.59)
        s=np.linspace(0,1,29);z=lo+(hi-lo)*s
        wt=ease((11.56-abs(y))/.85)
        def contour(zv):
            raw=first(mask,y,zv);val=sheet(y,zv)
            # Width follows the pre-existing division below the pad. The depth
            # is measured against both sides at the same physical station.
            if abs(y)<3.4:
                local=(sheet(-1.5,zv)+sheet(1.5,zv))*.5
                d=.37-(sheet(0,zv)-local)
                val+=d*np.exp(-.5*(y/.77)**2)*ease((zv-lo)/2.)
            # Only blend against real exterior at the lateral ends.
            if wt<1:val=raw+wt*(val-raw)
            return val
        target=np.array([contour(zv) for zv in z])
        mix=ease((z-lo)/.70)*wt
        za=np.r_[z,hi+.33]
        xa=np.r_[target-.21*mix+.05*(1-mix),target[-1]-.20]
        actual=np.array([first(mask,y,zv) for zv in za])
        aft=np.maximum(xa+.32,np.minimum(actual+.65,seat+.52))
        # Last strip is explicitly in front of the axial stop. The cut below
        # removes this overlap, leaving a continuous graphite face and edge.
        aft[-2:]=np.minimum(aft[-2:],seat-1.80)
        def loop(heights,front,back):
            side=np.full(len(heights),y)
            return np.vstack([np.c_[front,side,heights],np.c_[back,side,heights][::-1]])
        addition.append(loop(za,xa,aft))
        zc=np.r_[z,hi+.025,upper]
        end=np.r_[target-.065*(1-mix),seat-1.43,seat-1.43]
        cut.append(loop(zc,np.full_like(zc,-328.),end))
    return np.array(addition),np.array(cut)
