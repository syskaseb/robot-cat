"""Digital installation with the actual board connectors and the unchanged
Pi entry. Only the moving head passage is revised. Each diameter is 2.1 mm.
"""
from pathlib import Path
import numpy as np,json,itertools
from mesh_core import readmesh,M
from cable import band
from luki_tasmy import solve
from neck_fit import joint
from head_parts import transform
from tof_route import head_path,tube
from layout_parts import placements
def raised(start,end,tan,i):
    p,_=head_path(start,end,tan);t=np.linspace(0,1,len(p))
    p[:,2]+=6.4*np.sin(np.pi*t)**2
    # Open a fan from four solder lands into the two rows at the neck entry.
    p[:,2]+=(i//2-.5)*3.2*np.sin(np.pi*t)**2
    return p
def stock_overlap(a,b):
    if np.any(np.minimum(a.bounding_box()[3:],b.bounding_box()[3:])<np.maximum(a.bounding_box()[:3],b.bounding_box()[:3])):return 0.
    return max(0.,(a^b).volume())
def run(folder,scene,endsfile,leadsfile,target):
    parts={};group={}
    from inspect_scene import classify
    for name in ['Jarzmo','Maska','Potylica','Oko_Cam','Oko_ToF','Kolnierz_staly','H19_FrontFrame_Print','D22_CSI_ParkingClip','Oslona_Yaw','D19D_YawSaddle','MG92B_Head_pitch','D20_F0_Open_Adapter','D24_FrontLowerShroud']:
        file=folder/(name+'.npz');parts[name]=readmesh(file if file.is_file() else scene/file.name)
        group[name]=classify(name)
    for file in scene.glob('*.npz'):
        name=file.stem
        if not name.startswith(('PITCH_','Pitch688','D22_Root_','D22_Back_')):continue
        a=np.load(file);v=a['v']
        if v[:,0].max()<-266 or v[:,0].min()>-99 or v[:,1].min()>62 or v[:,2].max()<160:continue
        try:parts[name]=readmesh(file)
        except ValueError:parts[name]=M.hull_points(v)
        group[name]=classify(name)
    ends=json.loads(endsfile.read_text('utf8'))['D21_ToF_Lead_Prototype'];b=placements(['D21_ToF'])['D21_ToF'];b[0,3]-=11.5
    ds=json.loads(leadsfile.read_text('utf8'))['przewody'];lines=[];tof=[]
    for i,(end,prev) in enumerate(zip(ends,ds)):
        path=raised(b[:,:3]@end['start']+b[:,3],np.array(end['end']),b[:,0],i);lead=tube(path,1.05);lines.append(lead)
        d=np.diff(path,axis=0);u,v=d[:-1],d[1:];r=np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1)*np.linalg.norm(u+v,axis=1)/(2*np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1.e-10))
        length=np.linalg.norm(d,axis=1).sum()
        tof.append(dict(zyla=prev['zyla'],poczatki_konce=[path[0].tolist(),path[-1].tolist()],dlugosc_w_glowie=length,przyrost=length-prev['odcinek_glowy_mm'],calosc=length+prev['ruchomy_mm']+prev['staly_mm']+12.,promien_min=r.min()))
    pair={(i,j):stock_overlap(u,v) for i,u in enumerate(lines) for j,v in enumerate(lines) if i<j}
    poses=[]
    for y,p in itertools.product([-20,-15,-10,-5,0,5,10,15,20],[-10,-5,0,5,10]):
        pts,w,n,rec=solve(y,p,11.5,147);ffd=band(pts,w,n);R,t=joint(y,p);a,o=joint(y,0)
        byframe={};tofworld=[transform(line,R,t) for line in lines]
        for kind,rot,off in [('fixed',np.eye(3),np.zeros(3)),('yaw',a,o),('pitch',R,t)]:
            byframe[kind]=[transform(s,rot.T,-rot.T@off) for s in [ffd,*tofworld]]
        hits={}
        for name,part in parts.items():
            for i,vol in enumerate(byframe[group[name]]):
                h=stock_overlap(part,vol)
                if h>.001:hits[name+'/'+str(i)]=round(h,4)
        between=[stock_overlap(fd,byframe['pitch'][0]) for fd in lines]
        poses.append(dict(**rec,kolizje=hits,CSI_ToF=between))
        print(y,p,hits,[round(x,3) for x in between],flush=True)
        target.write_text(json.dumps(dict(ToF=tof,pomiedzy_zylami={str(k):v for k,v in pair.items()},czesci=list(parts),CSI=poses),indent=1))
if __name__=='__main__':
    import sys
    run(*map(Path,sys.argv[1:6]))
