"""Sample the occupied neck interfaces in their true rotating frames. Units mm.
The swept stock is used to shape the hidden overlap; visible exterior comes from
the original dimensioned head profiles and a common surface about the pitch axis.
"""
from pathlib import Path
import sys,json
import numpy as np
from scipy.ndimage import affine_transform,distance_transform_edt,gaussian_filter
from PIL import Image,ImageDraw
from neck_fit import joint,FIX
from mesh_core import readmesh,export
from mesh_core import contour
from cable import sample,band
from head_parts import transform

STEP=1.
ORIGIN=np.array([-241.,-119.,68.])
SHAPE=(202,239,216)
def empty():return np.zeros(SHAPE,dtype=np.uint8)
def raster(s):
    out=empty();bb=np.asarray(s.bounding_box()).reshape(2,3)
    z0=max(0,int(np.floor((bb[0,2]-ORIGIN[2])/STEP)))
    z1=min(SHAPE[0],int(np.ceil((bb[1,2]-ORIGIN[2])/STEP))+1)
    for k in range(z0,z1):
        loops=s.slice(ORIGIN[2]+k*STEP).to_polygons()
        if not len(loops):continue
        img=Image.new('L',(SHAPE[2],SHAPE[1]));pen=ImageDraw.Draw(img)
        polys=[]
        for loop in loops:
            xy=np.asarray(loop);area=(xy[:,0]*np.roll(xy[:,1],-1)-xy[:,1]*np.roll(xy[:,0],-1)).sum()/2
            uv=np.rint((xy-ORIGIN[:2])/STEP).astype(int);polys.append((abs(area),area,uv))
        for _,area,uv in sorted(polys,key=lambda v:-v[0]):pen.polygon([tuple(row) for row in uv],fill=int(area>0))
        out[k]=np.asarray(img)
    return out
def to_frame(q,rot,off):
    mat=rot[::-1,::-1].copy()
    bias=((rot@ORIGIN+off-ORIGIN)/STEP)[::-1]
    return affine_transform(q,mat,bias,order=0,prefilter=False,mode='constant',cval=0)
def sweep(q,axis):
    result=q.copy()
    for a in (range(-20,21,2) if axis=='yaw' else range(-10,11,2)):
        if a==0:continue
        r,t=joint(a,0) if axis=='yaw' else joint(0,a)
        result|=to_frame(q,r,t)
    return result
def merged(paths):
    out=empty()
    for p in paths:out|=raster(readmesh(p))
    return out
def shell_volume(mask,margin,path):
    # Smooth only the internal clearance cutter. Reserve interpolation and
    # angular sampling allowance in addition to the printed running clearance.
    d=distance_transform_edt(~mask.astype(bool)).astype('f')*STEP
    field=margin-gaussian_filter(d,.65)
    field[[0,-1],:,:]=-1;field[:,[0,-1],:]=-1;field[:,:,[0,-1]]=-1
    # Marching surfaces used as machining tools may include ambiguous voxel
    # saddles. A 0.014 mm isolevel shift stays inside the sampling allowance.
    for iso,reduction in [(0.0137,.67),(-.0091,.42),(.0271,0.)]:
        try:
            body=contour(field,ORIGIN,STEP,level=iso,reduce=reduction)
            break
        except ValueError:
            continue
    else:
        np.savez_compressed(path.with_suffix('.npz'),field=field)
        raise ValueError(path)
    export(body,path);print(path.name,body.num_tri(),round(body.volume()),flush=True)

def run(native,out):
    out.mkdir(parents=True,exist_ok=True)
    static=FIX+['MG92B_Head_yaw']
    yaw=['D19D_YawSaddle','MG92B_Head_pitch','PITCH_FIXED_OUTER_RACE_CAP','PITCH_REAL_REMOVABLE_SERVO_SADDLE','F19_Field_MG_pitch','Pitch688']
    yaw.extend(p.stem for p in native.glob('PITCH_BEARING_CAP*.npz'))
    fixed_occ=merged(native/(n+'.npz') for n in static)
    fixed_y=sweep(fixed_occ,'yaw')
    yaw_occ=merged(native/(n+'.npz') for n in yaw)
    # The real shell at the bottom and the setup pin remain on their assembly datums.
    from mechanical import sleeve
    base_sleeve=raster(sleeve(native))
    combined=sweep(fixed_y|yaw_occ|base_sleeve,'pitch')
    shell_volume(combined,4.7,out/'zajete-w-pitch.stl')
    cp=empty()
    for y in (-20,-10,0,10,20):
        for p in (-10,-5,0,5,10):
            xyz,w,n,_=sample(y,p);s=band(xyz,w,n)
            rot,t=joint(y,p)
            cp|=raster(transform(s,rot.T,-rot.T@t))
    shell_volume(cp,3.2,out/'csi-w-pitch.stl')
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
