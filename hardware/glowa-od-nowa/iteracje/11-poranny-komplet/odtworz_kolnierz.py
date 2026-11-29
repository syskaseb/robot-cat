"""Replay the selected, boundary-locked facet substitutions on the I11 collar."""
from pathlib import Path
import sys,numpy as np
from scipy.spatial import cKDTree
def run(base,out,patch):
    before=np.load(base/'Kolnierz_staly.npz');edit=np.load(patch)
    v,f=before['v'],before['f'];canonical=cKDTree(v).query(v)[1]
    keep=np.ones(len(f),bool);keep[edit['usun']]=False
    ff=np.vstack([canonical[f[keep]],edit['dodaj']])
    ids,local=np.unique(ff,return_inverse=True);out.mkdir(exist_ok=True)
    np.savez_compressed(out/'Kolnierz_staly.npz',v=v[ids],f=local.reshape(-1,3))
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
