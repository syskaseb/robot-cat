"""Join the drawn head to the full original pitch-roof interface. The dorsal
overlap and real yaw rim are retained; clear the re-used lower stock locally."""
from pathlib import Path
import numpy as np,sys,json
from mesh_core import M,box,readmesh,export
from mechanical import JOINT,CAP_X,CAP_POS,ROOT_X,ROOT_POS,body_lug,pad_lug,section_band,carrier,sleeve,throat_cut
from nape_section import aft_tool
from neck_fit import inv
def local_clearance(src,original,out):
    hazards=['H19_FrontFrame_Print','D24_FrontLowerShroud','D19D_YawSaddle']
    boxes=[];records=[]
    for n in hazards:
        fixed=readmesh(src/(n+'.npz')).simplify(.045)
        for y in (range(-20,21,5) if n!='D19D_YawSaddle' else [0]):
            for p in range(-10,11,5):
                c=original^inv(fixed,y,p)
                if c.volume()<.002:continue
                for part in c.decompose():
                    if part.volume()<.001:continue
                    lo,hi=np.reshape(part.bounding_box(),(2,3))
                    # Cover the maximum displacement to the next pose. Clip to
                    # the measured stock-sweep below; these boxes only select it.
                    boxes.append(box(lo-5.2,hi+5.2))
                    records.append([n,y,p,lo.tolist(),hi.tolist()])
    (out/'lokalne-narozniki.json').write_text(json.dumps(records),encoding='utf8')
    if not boxes:return None
    return M.batch_boolean(boxes,__import__('manifold3d').OpType.Add)

def run(form,face,src,space,out):
    out.mkdir(parents=True,exist_ok=True)
    outer=readmesh(form/'surface.stl');skin=readmesh(face/'Czaszka.stl')
    low=throat_cut()
    front=(skin-low).trim_by_plane([-1,0,0],-(JOINT-.14))
    # Everything aft of the optical mask is a new smooth loft onto the actual
    # full moving neck rim. Allow a 2.3 mm axial overlap into its older edge.
    rear=skin.trim_by_plane([1,0,0],JOINT+.14)-aft_tool(offset=2.3)
    old=readmesh(src/'Ola_Pitchback.npz')
    selected=local_clearance(src,old,out)
    if selected:old=old-(selected^readmesh(space/'zajete-w-pitch.stl'))
    csi=readmesh(space/'csi-w-pitch.stl')
    old=old-csi
    rear=rear+old
    lower_access=box([-173.,-52.,92.],[-157.,-19.,113.])
    rear=rear-(readmesh(space/'zajete-w-pitch.stl')^lower_access)
    rim=section_band(outer,JOINT,JOINT-2.65,JOINT-.14,.90,6.25)
    tongue=section_band(outer,JOINT,JOINT-1.2,JOINT+2.6,3.85,5.95)
    allowance=section_band(outer,JOINT,JOINT+.1,JOINT+3.15,3.53,7.2)
    front=front+((rim+tongue)-low)
    rear=rear-allowance
    for y,z in ROOT_POS:front=front+body_lug(ROOT_X-12,ROOT_X-5,y,z,outer)
    for y,z in CAP_POS:
        front=front+body_lug(CAP_X-11.75,CAP_X-5.3,y,z,outer)
        rear=rear+body_lug(CAP_X-5.,CAP_X,y,z,outer)
        front=front+pad_lug(CAP_X-5.65,CAP_X-5.0,y,z)
    rear=rear-allowance
    parts={'Maska':front,'Potylica':rear,'Oslona_Yaw':sleeve(src),'Jarzmo':carrier(src)}
    for n in ('Oko_Cam','Oko_ToF','Nos','Rygiel_nosa'):parts[n]=readmesh(face/(n+'.stl'))
    for n,m in parts.items():
        parts_sorted=sorted(m.decompose(),key=lambda s:-s.volume())
        print(n,[(round(q.volume(),3),np.round(q.bounding_box(),1).tolist()) for q in parts_sorted[:4]],flush=True)
        if any(a.volume()>.05 for a in parts_sorted[1:]):raise ValueError(('Oddzielona część',n))
        m=parts_sorted[0]
        for tol in (.025,.015,.037,.008):
            try:export(m.set_tolerance(tol*.6).simplify(tol),out/(n+'.stl'));break
            except ValueError:continue
        else:raise ValueError(('Eksport',n))
if __name__=='__main__':run(*map(Path,sys.argv[1:6]))
