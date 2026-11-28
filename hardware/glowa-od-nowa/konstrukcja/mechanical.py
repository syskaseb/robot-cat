"""Movable skull and its removable rear shell. Original two-axis metal interfaces
remain at the purchased bearings; four existing M2x16 sets hold the printed parts."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial import ConvexHull
from mesh_core import M,readmesh,export,box,cylx,clean
from head_parts import move_module,eye_coordinate,EYE_SPEC
JOINT=-201.
ROOT_X=-207.0
ROOT_POS=[(57.,187.),(-57.,187.)]
CAP_X=JOINT+5.15
CAP_POS=[(57.,162.),(-57.,162.)]
def hullboxes(*pairs):
    pts=[]
    for lo,hi in pairs:
        for x in (lo[0],hi[0]):
            for y in (lo[1],hi[1]):
                for z in (lo[2],hi[2]):pts.append((x,y,z))
    return M.hull_points(pts)
def bridge(a,b,r):
    return hullboxes(*[(np.asarray(c)-r,np.asarray(c)+r) for c in (a,b)])
def section_band(outer,x,lo,hi,outer_offset,inner_offset):
    section=outer.rotate([0,-90,0]).slice(x)
    ring=section.offset(-outer_offset)-section.offset(-inner_offset)
    return M.extrude(ring,hi-lo).translate([0,0,lo]).rotate([0,90,0])
def throat_cut(margin=0):
    # The only lateral flare is a parabola (radius 62.5 mm at its vertex).
    # It clears the moving cheeks and retained stationary shoulder in combined yaw/pitch.
    ys=np.linspace(-135,135,73);v=[]
    for x in [-325.,-25.]:
        for z in [-45.,0.]:
            for y in ys:
                h=(101.5+1.35*(x+200.)+.008*y*y+margin) if z==0 else -45.
                v.append((x,y,h))
    # rectangular solid BELOW the continuous parabolic mouth
    n=len(ys);f=[]
    def quad(a,b,c,d):f.extend([[a,b,c],[a,c,d]])
    for i in range(n-1):
        quad(i,i+1,2*n+i+1,2*n+i);quad(n+i,3*n+i,3*n+i+1,n+i+1)
        quad(i,n+i,n+i+1,i+1);quad(2*n+i,2*n+i+1,3*n+i+1,3*n+i)
    quad(0,2*n,3*n,n);quad(n-1,2*n-1,4*n-1,3*n-1)
    return clean(v,f)
def body_lug(x0,x1,y,z,outer):
    s=np.sign(y)
    boss=cylx(x0,x1,5.45,y,z)
    # Dovetail-shaped rib widens at the skin; all its stock is inside the measured exterior.
    r=hullboxes(([x0,min(y,s*96),z-2.4],[x1,max(y,s*96),z+2.4]),([x0,s*90.-2,z-7],[x1,s*90.+2,z+7]))
    return (outer^(r+boss))-cylx(x0-1,x1+1,1.25,y,z)
def pad_lug(x0,x1,y,z):
    return cylx(x0,x1,5.45,y,z)-cylx(x0-1,x1+1,1.25,y,z)
def carrier(native):
    old=readmesh(native/'D21_Carrier.npz')
    stem=old^box([-183.,14.,109.],[-140.,38.,132.])
    # Purchased pitch journal and crosspin need exactly the old hole and flat.
    # Start the new spine forward of the complete pin and its washers.
    root=([-182.6,21.0,116.8],[-178.9,28.,126.0])
    mid=([-198.8,16.9,145.0],[-193.8,25.3,154.8])
    beam=([-221.5,-39.5,176.4],[-215.8,39.5,184.0])
    stem=stem+hullboxes(root,mid)+hullboxes(mid,beam)+box(*beam)
    for key,n in [('Cam','D21_Camera_OEM'),('ToF','D21_ToF')]:
        cy=EYE_SPEC[key][1];s=np.sign(cy)
        seat=old^box([-228,cy-15.7,130],[-198.6,cy+15.7,151.5])
        seat=move_module(seat,key)
        stem=stem+seat
        # The original optical screw bores and nuts stay in the copied seat. New
        # joining stock only touches the free rear end of its mounting rails.
        old_y=26.5 if key=='Cam' else -32.3
        old_z=142.6 if key=='Cam' else 139.4
        end=move_module(box([-201.8,old_y-2.,old_z-1.8],[-198.7,old_y+2.,old_z+1.8]),key)
        a=np.array(end.bounding_box()).reshape(2,3)
        local=([-221.2,s*33.0-3.0,177.3],[-216.2,s*33.0+3.,183.8])
        stem=stem+M.batch_hull([end,box(*local)])
    for y,z in ROOT_POS:
        lug=pad_lug(ROOT_X-5,ROOT_X,y,z)
        elbow=[ROOT_X-2.45,np.sign(y)*44.5,z-1.0]
        web=bridge([ROOT_X-2.45,y,z],elbow,np.array([2.42,3.1,3.0]))
        web=web+bridge(elbow,[-218.7,np.sign(y)*36.2,180.1],np.array([2.42,3.1,3.0]))
        stem=stem+lug+web
        stem=stem-cylx(ROOT_X-8,ROOT_X+1,1.25,y,z)
    # Real rear washer bearing face of both M2x10 ToF stacks. The 5.7 mm
    # counterbore remains open toward the maintenance side for washer + nut.
    for y in (-33.7,-46.4):
        counterbore=cylx(-209.834,-192.,2.87,y,139.49)
        stem=stem-move_module(counterbore,'ToF')
    # Support both flexible departures on the moving carrier. Cam pad lies
    # behind the ribbon. Tape can pass the two open notches outside its width.
    arm=hullboxes(([-200.9,25.2,141.35],[-198.9,27.8,144.2]),
                  ([-215.2,26.4,152.6],[-213.0,29.1,156.4]))
    pad=box([-215.25,26.4,153.2],[-213.0,53.6,157.2])
    for y in (27.7,50.4):
        pad=pad-box([-216.,y,154.0],[-212.2,y+1.9,156.4])
    stem=stem+move_module(arm+pad,'Cam')
    return stem

def sleeve(native):
    original=readmesh(native/'Ola_Neck_Sleeve.npz')
    # One rounded opening in the upper lip. Both lower bearings and all
    # original mounting holes are retained from the reference solid.
    ends=[M.cylinder(43.,12.,12.,96).translate([x,-16.5,181.5]) for x in (-143.,-125.)]
    return original-M.batch_hull(ends)

