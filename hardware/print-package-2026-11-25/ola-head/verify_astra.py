"""Measure only the replacement prints and their adjacent assembled hardware."""
import json
from itertools import combinations
import numpy as np
import trimesh
import manifold3d as mf
from head_surface import W,HERE,EYES,to_mf,to_mesh,optic_manifold
from assemble_head import use_fixture,clearance_models
from neck_shroud import pitch,yaw,source
from head_checks import POSES,FIXED,load_mesh,contact,moved
from _common import filesystem_sha

def world(n):
    return to_mf(load_mesh(W,n))

def describe(a,b):
    h=a^b
    v=h.volume()
    row={'mm3':round(float(v),6)}
    if abs(v)>.001:
        row['bounds']=np.array(h.bounding_box()).round(3).tolist()
    return row

def local_checks():
    names=json.loads((W/'final-visual-objects.json').read_text())
    parts={n:world(n) for n in names}
    c=parts['Ola_Cranium']
    rear=parts['Ola_Pitchback']
    sleeve=parts['Ola_Neck_Sleeve']
    original_back=to_mf(use_fixture('D19D_PitchBack'))
    eave=rear-original_back
    optics={n:{f[0]:describe(a,optic_manifold(f,.12)) for f in EYES} for n,a in parts.items()}
    pairs={a+'/'+b:describe(parts[a],parts[b]) for a,b in combinations(names,2)}
    hardware=clearance_models()
    # The manufacturing offsets above are reserve envelopes. Measure
    # actual source dimensions separately for seating and insertion.
    raw=json.loads((W/'interfaces'/'mounted-hardware-solid-triangles.json').read_text())
    nominal=dict(hardware)
    for n in ('D21_Camera_OEM','D21_ToF'):
        nominal[n]=mf.Manifold.hull_points(np.concatenate([q['vertices'] for q in raw[n]]))
    s=raw['D21_Carrier'][0]
    nominal['D21_Carrier']=to_mf(trimesh.Trimesh(s['vertices'],s['faces']))
    installed={}
    for n in ('Ola_Cranium','Ola_Insert_Cam','Ola_Insert_ToF','Ola_Iris_Cam','Ola_Iris_ToF'):
        installed[n]={k:describe(parts[n],v) for k,v in nominal.items()}
    routes={}
    # Front-loaded inserts and both existing populated carrier payloads.
    front_parts=['Ola_Nose','Ola_Insert_Cam','Ola_Insert_ToF','Ola_Iris_Cam','Ola_Iris_ToF','Ola_Ear_Inlay_L','Ola_Ear_Inlay_R']
    for name in front_parts:
        stationary=c
        if 'Iris' in name:
            stationary+=parts[name.replace('Iris','Insert')]
        routes[name]=[{'dx':d,**describe(stationary,parts[name].translate((d,0,0)))}
                      for d in (-18.,-10.,-5.,-2.,-1.,-.5,-.2,0.)]
    mounting=c+parts['Ola_Insert_Cam']+parts['Ola_Insert_ToF']
    screws=[n for n in nominal if n.startswith(('D21_CAM_primary_','D21_TOF_primary_')) and '_fullM2' in n]
    for name in ['D21_Carrier','D21_Camera_OEM','D21_ToF',*screws]:
        for d in (40.,20.,10.,6.,3.,1.,0.):
            routes.setdefault(name,[]).append({'dx':d,**describe(mounting,nominal[name].translate((d,0.,0.)))})
    routes['Pitchback_on_bench']=[{'dx':d,**describe(c,rear.translate((d,0.,0.)))}
                                 for d in (40.,25.,16.,10.,6.,3.,1.,.4,0.)]
    local={'optics_margin_mm':.12,'all_optics':optics,'changed_pairs':pairs,'module_envelopes':installed,
           'bench_assembly':routes,'physical_pass':False}
    path=W/'astra-local.json'
    path.write_text(json.dumps(local,indent=2))
    for key,r in pairs.items():
        if abs(r['mm3'])>.002:print('static',key,r,flush=True)
    for name,rows in routes.items():
        hits=[(r['dx'],r['mm3']) for r in rows if abs(r['mm3'])>.002]
        if hits:print('insertion',name,hits,flush=True)
    for name,rows in optics.items():
        if any(abs(v['mm3'])>.0001 for v in rows.values()):print('optical',name,rows,flush=True)
    for name,rows in installed.items():
        if any(abs(v['mm3'])>.001 for v in rows.values()):print('device',name,rows,flush=True)

def clearance_over_motion(body, obstacle, yaw_range, pitch_range):
    # A radial speed bound extends each measured mid-pose clearance to
    # the entire rectangular angle interval. Further subdivide only
    # intervals where the measured distance could close between poses.
    xyz=to_mesh(body).vertices
    rp=float(np.linalg.norm((xyz-[-159.,0.,121.])[:,[0,2]],axis=1).max())
    ry=float(np.linalg.norm((xyz-[-130.,0.,127.])[:,[0,1]],axis=1).max())
    ry+=rp*np.deg2rad(max(abs(p) for p in pitch_range))
    minimum=8.;lower=8.;tests=0;worst=None;collisions=[];uncertain=[]
    def visit(ya,yb,pa,pb):
        nonlocal minimum,lower,tests,worst
        y,p=(ya+yb)/2.,(pa+pb)/2.
        posed=yaw(pitch(body,p),y)
        gap=posed.min_gap(obstacle,8.)
        tests+=1
        if gap<minimum:
            minimum=gap;worst=(y,p)
        by=ry*np.deg2rad((yb-ya)/2.)
        bp=rp*np.deg2rad((pb-pa)/2.)
        guaranteed=gap-by-bp
        if guaranteed>.08:
            lower=min(lower,guaranteed)
            return
        if gap<.0001:
            collisions.append(dict(y=y,p=p,**describe(posed,obstacle)))
            lower=0.
            return
        if max(yb-ya,pb-pa)<.04:
            lower=min(lower,max(0.,guaranteed));uncertain.append((y,p,gap));return
        if by>=bp:
            visit(ya,y,pa,pb);visit(y,yb,pa,pb)
        else:
            visit(ya,yb,pa,p);visit(ya,yb,p,pb)
    visit(*yaw_range,*pitch_range)
    return dict(poses=tests,smallest_sample_mm=round(minimum,4),at_yaw_pitch=worst,
        all_pose_lower_bound_mm=float(np.floor(lower*10000.)/10000.),radius_bounds_mm=[round(ry,3),round(rp,3)],
        contact=collisions,uncertified=uncertain)

def vertical_entry():
    # Rigid sweep of the added material with the head installed neutral.
    # The four inherited flexing catches retain their original entry.
    panel=to_mf(trimesh.load_mesh(W/'Astra_fixed_root_only.stl'))
    neighbors={n:world(n) for n in ('Ola_Neck_Sleeve','Ola_Cranium','Ola_Pitchback')}
    for name in ('H19_FrontFrame_Print','D24_FrontLowerShroud','D19D_YawSaddle','MG92B_Head_pitch'):
        neighbors[name]=source(name)
    report={}
    for n,part in neighbors.items():
        intervals=[(0.,60.)];bound=8.;tested=0
        while intervals:
            a,b=intervals.pop();d=(a+b)/2.
            gap=panel.translate((0.,0.,d)).min_gap(part,8.)
            tested+=1
            if gap-(b-a)/2.>.09:
                bound=min(bound,gap-(b-a)/2.)
            else:
                assert b-a>.005,(n,d,gap)
                intervals.extend(((a,d),(d,b)))
        report[n]={'intervals':tested,'lower_bound_mm':float(np.floor(bound*10000)/10000)}
    return report

def movement():
    from neck_shroud import arch
    from fixed_neck import selected_print
    sleeve,face,back,root=[world(n) for n in ('Ola_Neck_Sleeve','Ola_Cranium','Ola_Pitchback','Ola_Fore_Collar')]
    addition=to_mf(trimesh.load_mesh(W/'Astra_fixed_root_only.stl'))
    fixed={n:source(n) for n in FIXED}
    fixed['D24_ForeSkin']=selected_print('D24_ForeSkin')
    report={'swept_interfaces':{},'assembly':{},'posed_hardware':{},'csi':{},'physical_pass':False}
    def swept(name,a,b,ys,ps):
        row=clearance_over_motion(a,b,ys,ps)
        report['swept_interfaces'][name]=row
        print(name,row,flush=True)
    yr=(-20.,20.);pr=(-10.,10.);zero=(0.,0.)
    eave=back-to_mf(use_fixture('D19D_PitchBack'))
    for n,obj in [('yaw_sleeve',sleeve),('pitchback',back),('cranium',face)]:
        swept(n+('/added_root' if n=='yaw_sleeve' else '/whole_fixed_collar'),obj,
              addition if n=='yaw_sleeve' else root,yr,zero if n=='yaw_sleeve' else pr)
    for n,obj in fixed.items():
        swept('yaw_arch/'+n,arch(),obj,yr,zero)
    swept('pitchback/yaw_arch',back,arch(),zero,pr)
    swept('cranium/yaw_arch',face,arch(),zero,pr)
    swept('pitch_eave/inherited_yaw_cover',eave,selected_print('E19_UpperYawCover'),zero,pr)
    # Root and base seat surfaces share original bearing planes. Check
    # the newly added material throughout first insertion, before the head.
    for dz in (60.,40.,25.,16.,10.,5.,2.,1.,0.):
        shifted=addition.translate((0,0,dz))
        report['assembly'][str(dz)]={n:describe(shifted,s) for n,s in
            [('yaw_sleeve',sleeve),('front_frame',fixed['H19_FrontFrame_Print']),('pitchback',back),('cranium',face)]}
    for name in ('D22_Back_L_Driver','D22_Back_R_Driver','D22_Root_L_Driver','D22_Root_R_Driver'):
        tool=source(name)
        report['assembly'][name]={n:describe(tool,s) for n,s in
            [('root_addition',addition),('pitch_eave',eave),('yaw_arch',arch())]}
    report['inherited_yaw_mount']={}
    old_yaw=selected_print('E19_UpperYawCover')
    for d in (-20,0,20):
        report['inherited_yaw_mount'][str(d)]={
            'original_mm':round(yaw(old_yaw,d).min_gap(fixed['D24_ForeSkin'],5.),5),
            'new_mm':round(yaw(sleeve,d).min_gap(root,5.),5)}
    report['joint_unions_mm3']={
        'pitchback':round((to_mf(use_fixture('D19D_PitchBack')) ^ __import__('collar').pitch_eave()).volume(),3),
        'yaw_sleeve':round((old_yaw^arch()).volume(),3)}
    from fixed_neck import side_return
    side=side_return(fixed['D24_ForeSkin'])
    report['joint_unions_mm3']['fixed_lateral_return']=round((side^fixed['D24_ForeSkin']).volume(),3)
    for n in ('H19_FrontFrame_Print','D24_FrontLowerShroud'):
        swept('fixed_side/'+n,side,fixed[n],zero,zero)
    for n in ('D19D_YawSaddle','MG92B_Head_pitch','PITCH_HORN_ROOF_JOURNAL',
              'PITCH_SHAFT_FRAME_POSITIVE_CROSSPIN_full_screw'):
        swept(n+'/fixed_side',source(n),side,yr,pr if n.startswith('PITCH') else zero)
    report['side_install']={}
    for n in ('D19D_YawSaddle','MG92B_Head_pitch','PITCH_HORN_ROOF_JOURNAL',
              'PITCH_SHAFT_FRAME_POSITIVE_CROSSPIN_full_screw',
              'D22_Back_L_Driver','D22_Back_R_Driver','D22_Root_L_Driver','D22_Root_R_Driver'):
        q=source(n)
        report['side_install'][n]={'installed':describe(q,side),
                                  'distance_mm_capped_50':round(side.min_gap(q,50.),3)}
    # The gimbal is assembled before optics, the crosspin accessed from
    # below. The complete screw remains on the opposite (positive Y) side.
    pin=source('PITCH_SHAFT_FRAME_POSITIVE_CROSSPIN_full_screw')
    report['side_install']['bottom_access_to_crosspin_Y_separation_mm']=round(pin.bounding_box()[1]-side.bounding_box()[4],3)
    # Lower the integral fore fairing after building the gimbal on the bench.
    for dz in (60.,30.,12.,6.,2.,0.):
        report['side_install']['fore_panel_entry_dz_'+str(dz)]={
            n:describe(side.translate((0.,0.,dz)),source(n)) for n in ('D19D_YawSaddle','MG92B_Head_pitch')}
    lead_data=json.loads((W/'interfaces'/'side-occupied.json').read_text())
    report['side_leads']={}
    for n,row in lead_data.items():
        if n.startswith('PITCH_SHAFT'):continue
        # The fixed side is tested against both the drawn route and its
        # full yaw sweep. Include full solid envelopes, and 3 mm around
        # each chord of the supplementary line-only cable references.
        if 'edge_points' in row:
            from assemble_head import box
            boxes=[]
            for edge in row['edge_points']:
                for v1,v2 in zip(edge,edge[1:]):
                    ends=np.array([v1,v2]);low=ends.min(axis=0)-3.;high=ends.max(axis=0)+3.
                    boxes.append(box(low,high-low))
            envelope=mf.Manifold.batch_boolean(boxes,mf.OpType.Add)
        else:
            envelope=mf.Manifold.hull_points(load_mesh(W/'interfaces',n).vertices)
        report['side_leads'][n]=clearance_over_motion(envelope,side,yr,zero)
        print('lead',n,report['side_leads'][n],flush=True)
    for y,p in POSES:
        nodes={'sleeve':yaw(sleeve,y),'cranium':yaw(pitch(face,p),y),'pitchback':yaw(pitch(back,p),y),'fixed_root_addition':addition}
        report['posed_hardware'][str((y,p))]={n:{k:describe(a,q) for k,q in fixed.items()}
            for n,a in nodes.items() if n in ('cranium','pitchback')}
        for n,a in nodes.items():
            model=to_mesh(a)
            for k in ('move','park'):
                cable=load_mesh(W/'interfaces',f'CSI_{k}_{y}_{p}')
                row=contact(model,cable)
                report['csi'][str((y,p,n,k))]=row
                if row['surface_pairs']:print('cable',y,p,n,k,row,flush=True)
    report['checked_mesh_sha256']={n:filesystem_sha(W/(n+'.stl')) for n in
        ('Ola_Neck_Sleeve','Ola_Cranium','Ola_Pitchback','Ola_Fore_Collar')}
    report['checked_native_sha256']=json.loads((HERE/'native-head-readback.json').read_text())['sha256']
    (W/'astra-motion.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    import sys
    if '--motion' in sys.argv: movement()
    else: local_checks()
