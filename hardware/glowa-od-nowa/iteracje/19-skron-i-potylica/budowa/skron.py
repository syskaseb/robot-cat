"""Forward optical assembly carried on two extended shoulders. Units mm, +X aft."""
from pathlib import Path
import numpy as np,sys,json
from luki import ease,curve,back_sheet,pads
from mesh_core import readmesh
SHIFT=11.5
def temples(v):
    x,y,z=v.astype(float).T
    # The edge of the yoke/face mounting land remains in its original plane.
    # Space the two construction sections more broadly in the free skin.
    r=np.hypot(abs(y)-57.,z-187.)
    fixed=-205.-17.8*(1.-ease((r-5.8)/18.))
    start=-237.
    q=v.copy();q[:,0]=x-SHIFT*ease((fixed-x)/(fixed-start))
    return q
def neck(v,m):
    x,y,z=v.astype(float).T;s=np.abs(y);old=back_sheet(m).ev(z,s)
    axis=curve([(201,-124.9),(204,-125.3),(206,-127.),(210,-135.7),(214,-141.05),
                (218,-143.35),(224,-143.60),(231,-144.35),(239,-146.9),
                (247,-152.8),(255,-164),(264,-182)],z)
    k=curve([(201,.0058),(206,.00565),(211,.0023),(217,.0008),(224,.00098),
             (234,.0026),(244,.0049),(258,.009)],z)
    c=curve([(201,1.),(212,1.5),(225,2.7),(242,4.),(258,4.5)],z)*1e-7
    target=axis-k*s*s-c*s**4
    lower=211.9-6.1*ease((s-7.)/29.)
    w=ease((z-lower)/7.9)*ease((266-z)/15)*ease((78-s)/12)*ease((x+180.)/25)
    w*=ease((x-old+18.)/12.)
    q=v.copy();q[:,0]=x+w*(target-old)
    # Front part of the ear base has a common boundary with the mask.
    return temples(q)
def carrier(v,f):
    """Split the free optical shoulders and insert a prismatic span; both original
    end faces, board seats, holes, washers, and the shaft remain rigid."""
    cut=-224.17
    side=v[:,0]<cut
    q=v.astype(float).copy();q[side,0]-=SHIFT
    verts=q.tolist();new=[];edges={}
    def clip(a,b):
        key=tuple(sorted((int(a),int(b))))
        if key not in edges:
            i,j=key;p=v[i].astype(float);d=v[j].astype(float)-p
            t=p+d*((cut-p[0])/d[0]);left=t.copy();left[0]-=SHIFT
            edges[key]=(len(verts),len(verts)+1);verts.extend([left.tolist(),t.tolist()])
        return edges[key]
    crossed=np.any(side[f],axis=1)&~np.all(side[f],axis=1)
    for tri in f[crossed]:
        pieces=[[],[]]
        for i,j in zip(tri,np.roll(tri,-1)):
            pieces[int(not side[i])].append(int(i))
            if side[i]!=side[j]:
                a,b=clip(i,j);pieces[0].append(a);pieces[1].append(b)
                if side[i]:exit_l,exit_r=a,b
                else:enter_l,enter_r=a,b
        for items in pieces:
            for j in range(1,len(items)-1):new.append([items[0],items[j],items[j+1]])
        # Outer wall follows the oriented section of the original triangle.
        new.extend([[enter_l,exit_l,exit_r],[enter_l,exit_r,enter_r]])
    return np.array(verts,'f'),np.vstack([f[~crossed],np.array(new,'i')])
