"""Front-accessible inner-ear surface and thin rim kept as original native stock."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from panel import slab,ease
def ear_stock(a,colors):
    palette,count=np.unique(colors,axis=0,return_counts=True)
    brown=a['v'][a['f'][(colors==palette[count.argmin()]).all(1)]]
    samples=np.vstack((brown.reshape(-1,3),brown.mean(1),(brown[:,0]+brown[:,1])*.5,
                       (brown[:,1]+brown[:,2])*.5,(brown[:,2]+brown[:,0])*.5))
    y=np.arange(-100.,100.01,.5);z=np.arange(227.,305.01,.5)
    Y,Z=np.meshgrid(y,z,indexing='ij')
    tree=cKDTree(samples[:,1:])
    d,idx=tree.query(np.c_[Y.ravel(),Z.ravel()],k=10)
    # Back of the guard stays inside the ear. The front is the original
    # shell including its reinforced free edge and the open bowl.
    x=np.max(samples[idx,0],axis=1).reshape(Y.shape)+1.4
    x=gaussian_filter(x,.9)
    taper=ease((4.8-d[:,0].reshape(Y.shape))/1.8)
    return slab(y,z,-302.,-300.+(x+300.)*taper)
