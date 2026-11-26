"""Rounded face reliefs in the installed sensor frame, dimensions in mm."""
import numpy as np
from orbit import morph
from head_surface import ellipse, blend, interpolate, mesh_sdf, EYES, W, EAR

def eased(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def outline(x,y,z):
    # One oval cranium. The frontal displacement dies away around its sides
    # so that the cheek remains part of the temple all the way to the ear.
    v=abs(y)
    face=eased((-x-162.)/38.)
    brow_z=158.+.15*(v-40.)
    brow=10.4*np.exp(-((v-43.)/33.)**2-((z-brow_z)/21.)**2)
    cheek=16.*np.exp(-((v-42.)/29.)**2-((z-123.)/19.)**2)
    bridge=7.2*np.exp(-(v/(10.+.23*np.clip(z-120.,0.,65.)))**2-((z-143.)/30.)**2)
    # Shallow incised boundaries turn outward at the crown.
    line=11.+.48*np.clip(z-122.,0.,85.)
    relief=.95*np.exp(-((v-line)/1.65)**2)*eased((z-122.)/10.)*eased((212.-z)/13.)
    xp=x+face*(brow+cheek+bridge-relief)
    skull=ellipse(xp,y,z,(-175.5,0.,150.),(55.5,82.,65.))
    chin=ellipse(x,y,z,(-222.5,0.,93.5),(19.0,26.,10.5))
    skull=blend(skull,ellipse(x,y,z,(-180.,0.,104.),(33.8,43.,27.3)),7.0)
    skull=blend(skull,chin,6.2)
    for s in (-1.,1.):
        lower=ellipse(x,y,z,(-211.,s*42.,125.),(19.,34.,21.))
        skull=blend(skull,lower,9.)
        # Pads meet at a shallow philtrum; their lower edges stand out
        # ahead of the shorter chin. The outer half leads back into cheek.
        pad=ellipse(x-.27*(s*y-18.),y,z-.12*(s*y-18.),(-235.6,s*18.0,108.4),(15.4,22.,14.3))
        skull=blend(skull,pad,5.5)
    bridge_tip=ellipse(x,y,z,(-237.8,0.,123.),(12.,11.5,14.8))
    skull=blend(skull,bridge_tip,5.0)
    # Round the split and mouth into the surface rather than detaching the pads.
    slit=ellipse(x,y,z,(-250.4,0.,105.),(9.8,2.4,10.8))
    skull=-blend(-skull,slit,1.35)
    cx,cy,rx,ry=np.moveaxis(interpolate(EAR,z),-1,0)
    ear=(np.sqrt(((x-cx)/rx)**2+((v-cy)/ry)**2)-1.)*np.minimum(rx,ry)
    ear=np.maximum(ear,np.maximum(EAR[0,0]-z,z-EAR[-1,0]))
    return blend(np.minimum(skull,ellipse(x,y,z,(-224.,0.,109.),(10.,14.,11.))),ear,8.)

def pocket(x,y,z,f):
    # Flared teardrop socket leans up to the outside corner. The frontal
    # cut is taller under the brow than at the tear duct, with a lower lip.
    u=(y-f[2])*np.sign(f[2])
    dz=z-142.
    dep=np.maximum(0.,-223.67-x)
    width=16.6+1.45*dep
    height=16.6+.55*dep
    tilt=.12*u*eased(dep/10.)
    exponent=2.+1.35*eased(dep/11.)
    corner=(np.abs(u)/width)**exponent+np.abs((dz-tilt)/height)**exponent
    radial=(corner**(1./exponent)-1.)*height
    return np.maximum(radial,x+223.67)

def bowl_profile(y,z):
    cx,cy,rx,ry=np.moveaxis(interpolate(EAR,z),-1,0)
    transverse=(abs(y)-cy)/ry
    q=np.sqrt((transverse/.79)**2+((z-219.6)/28.9)**2)
    front=cx-rx*np.sqrt(np.maximum(0.,1.-transverse**2))
    depth=1.35+np.minimum(13.2,.92*rx)*np.maximum(0.,1.-q*q)
    return q,front+depth,ry

def shell(x,y,z):
    shift=morph(abs(y)-40.,z-142.)
    x=x-shift*eased((-x-184.)/27.)
    d=outline(x,y,z)
    q,bottom,ry=bowl_profile(y,z)
    bowl=-blend(-(q-1.)*np.minimum(20.,ry),bottom-x,1.05)
    outer=-blend(-d,bowl,1.05)
    # Carve the optical recess BEFORE hollowing the face: its own inside
    # offset forms the full tunnel wall even where the brow projects.
    for f in EYES:
        cavity=pocket(x,y,z,f)
        outer=-blend(-outer,cavity,1.6)
    # The short snout terminates in two distinct swept pads, ahead of the
    # lower orbit. Only the measured optical space limits the upper bridge.
    tip=ellipse(x-.54*(z-124.),y,z,(-237.7,0.,124.),(9.,11.5,19.5))
    pads=tip
    for side in (-1.,1.):
        u=side*y
        pad=ellipse(x-.25*(u-16.),y,z-.10*(u-16.),
                    (-235.4,side*16.8,108.3),(15.8,21.2,13.8))
        pads=blend(pads,pad,3.3)
    for f in EYES:
        d1=(abs(y-f[2])-5.1)/1.235
        d2=(abs(z-142.)-5.1)/.662
        allowed=-219.-np.maximum(d1,d2)
        pads=-blend(-pads,x-allowed,2.8)
    outer=blend(outer,pads,3.4)
    split=ellipse(x,y,z,(-250.,0.,105.),(9.5,2.05,9.3))
    outer=-blend(-outer,split,1.1)
    # Ease the existing optical corner into the brow instead of leaving
    # a hard tool-plane at the upper inner corner of the functional eye.
    for f in EYES:
        wx=x+shift*eased((-x-184.)/27.)
        depth=np.maximum(0.,-219.-wx)
        opening=np.maximum(abs(y-f[2])-5.10-1.235*depth,abs(z-142.)-5.10-.663*depth)
        opening=np.maximum(opening,wx+218.8)
        outer=-blend(-outer,opening,2.1)
    # An offset in this field keeps the narrow boundary between the two
    # cheeks substantial where the complete sensor wells reach the bridge.
    web=ellipse(x,y,z,(-224.,0.,109.),(8.8,13.,10.2))
    skin=np.minimum(np.maximum(outer,-(outer+3.55)),web)
    u=abs(y)-40.
    oval=np.sqrt((u/27.5)**2+((z-142.-.12*u)/21.7)**2)
    rib=np.maximum(abs(oval-1.)*21.7-3.8,x+214.9-.235*u)
    skin=np.minimum(skin,np.maximum(outer,rib))
    return np.maximum(skin,np.minimum(x+155.,35.-np.sqrt(y*y+(z-150.)**2)))

def make_parts():
    ranges=((-265.,-115.),(-92.,92.),(74.,254.))
    mesh_sdf(ranges,shell,.71).export(W/"Ola_Cranium_Study.stl")
    mesh_sdf(ranges,outline,.88).export(W/"Ola_Outer_Tool.stl")
    # Rounded triangular nose: smooth elliptical horizontal sections taper
    # toward the lower tip; its back face meets the front-loaded pin.
    def nose_field(x,y,z):
        world_x,world_z=x,z
        x=x-4.9
        z=z+3.3
        # Three rounded edges give a softly triangular frontal contour.
        a=abs(y)*.94-(z-114.6)*.63-4.8
        b=z-119.4
        triangle=-blend(-a,-b,2.7)
        front=-257.9+.029*y*y+.08*(z-116.)**2
        n=-blend(-triangle,-np.maximum(front-x,x+244.5),2.9)
        for s in (-1,1):
            pit=ellipse(x,y,z,(-257.1,4.4*s,113.6),(2.15,1.65,1.2))
            n=-blend(-n,pit,.55)
        forward=-219.-np.maximum((40.-abs(y)-5.15)/1.235,(142.-world_z-5.15)/.662)
        return -blend(-n,world_x-forward,1.3)
    mesh_sdf(((-259.,-236.),(-14.,14.),(102.,119.)),nose_field,.29).export(W/"Ola_Nose_Study.stl")
    for s,tag in ((-1,"R"),(1,"L")):
        def liner(x,y,z):
            q,bottom,ry=bowl_profile(y,z)
            footprint=(q-.895)*np.minimum(20.,ry)
            return np.maximum(footprint,np.maximum(x-bottom+.30,bottom-1.73-x))
        mesh_sdf(((-219.,-168.),(36.,89.) if s>0 else (-89.,-36.),(189.,250.)),liner,.36).export(W/("Ola_Ear_Inlay_Study_"+tag+".stl"))

if __name__=="__main__":
    make_parts()
