"""Keep the native graphite tones attached to their actual anterior bowl surfaces."""
from pathlib import Path
import numpy as np,sys
from scipy.spatial import cKDTree
from trimesh.triangles import closest_point
from podzial import rgba
def restore(base,native,output):
    a=np.load(base/'Potylica.npz');colors=rgba(native,'Potylica')
    palette,count=np.unique(colors,axis=0,return_counts=True)
    brown,skin=palette[count.argmin()],palette[count.argmax()]
    tris=a['v'][a['f'][(colors==brown).all(1)]].astype(float)
    tree=cKDTree(tris.mean(1))
    b=np.load(output/'Potylica.npz');q=b['v'][b['f']].mean(1)
    result=np.tile(skin,(len(q),1))
    possible=np.flatnonzero((q[:,2]>tris[:,:,2].min()-.002)&(q[:,2]<tris[:,:,2].max()+.002)&(tree.query(q)[0]<6.))
    for ids in np.array_split(possible, max(1,len(possible)//1000)):
        _,nearest=tree.query(q[ids],k=16)
        query=np.repeat(q[ids],16,axis=0)
        pts=closest_point(tris[nearest.ravel()],query)
        distance=np.linalg.norm(pts-query,axis=1).reshape(-1,16).min(1)
        result[ids[distance<.0005]]=brown
    np.save(output/'Potylica-rgba.npy',result)
if __name__=='__main__':restore(*map(Path,sys.argv[1:4]))
