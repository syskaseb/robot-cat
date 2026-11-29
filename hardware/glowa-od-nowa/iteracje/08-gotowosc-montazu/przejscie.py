"""Measure the local slit against the rolling U in the moving sleeve reference."""
from petla import paths
from mesh_core import readmesh
from neck_fit import joint,Y
from tof_route import tube
import numpy as np,sys,json
from pathlib import Path
def rows(sleeve):
 rows=[]
 for yaw in range(-20,21,4):
  for pitch in range(-10,11,5):
   R,t=joint(yaw,0)
   for i,p in enumerate(paths(yaw,pitch,0)):
    q=(p-t)@R
    rad=np.linalg.norm(q[:,:2]-Y[:2],axis=1)
    # Only the outgoing leg around the moving sleeve.
    ind=np.where((rad>46)&(rad<93)&(q[:,1]<6)&(np.arange(len(q))<len(q)*.63))[0]
    if not len(ind):continue
    q=q[max(0,ind[0]-2):ind[-1]+3];u=tube(q,1.05,16);c=u^sleeve
    if c.volume()>.00005:
     v=c.to_mesh().vert_properties[:,:3]
     phi=np.degrees(np.arctan2(v[:,1],v[:,0]-Y[0]));r=np.hypot(v[:,1],v[:,0]-Y[0])
     rows.append([yaw,pitch,i+11,round(c.volume(),4),*[round(float(k),3) for k in [phi.min(),phi.max(),v[:,2].min(),v[:,2].max(),r.min(),r.max()]]])
 return rows
if __name__=='__main__':
    detected=rows(readmesh(Path(sys.argv[1])))
    Path(sys.argv[2]).write_text(json.dumps({'pozy':55,'zyly':4,'przeciecia_powyzej_000005_mm3':detected},indent=2))
