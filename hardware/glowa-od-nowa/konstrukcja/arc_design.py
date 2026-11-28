"""Tangent biarcs. All input tangents are directed from the start to the end."""
from math import atan2, degrees, radians, cos, sin
from dataclasses import dataclass
import numpy as np

def unit(v):
    a=np.asarray(v,dtype=float)
    return a/np.linalg.norm(a)

@dataclass
class Edge:
    kind:str
    p:np.ndarray

    def points(self,n=80):
        if self.kind=='line':return self.p.copy()
        center,(r,start),(stop,_)=self.p
        angles=np.radians(np.linspace(start,stop,n))
        return center+r*np.column_stack((np.cos(angles),np.sin(angles)))

    def ends(self):
        v=self.points(2)
        return v[0],v[1]

    def tangents(self):
        if self.kind=='line':
            v=unit(self.p[1]-self.p[0])
            return v,v
        _,(_,a),(b,_)=self.p
        return tuple(np.sign(b-a)*np.array([-sin(radians(s)),cos(radians(s))]) for s in (a,b))

    def reverse(self):
        if self.kind=='line':return line(*self.p[::-1])
        c,(r,a),(b,_)=self.p
        return arc(c,r,b,a)

def line(a,b):return Edge('line',np.array([a,b],dtype=float))

def arc(c,r,start,end):return Edge('arc',np.array([c,[r,start],[end,0]],dtype=float))

def tangent_arc(p,t,q):
    p=np.asarray(p,dtype=float);d=np.asarray(q)-p
    n=np.array([-t[1],t[0]])
    perp=np.dot(d,n)
    if abs(perp)<1e-10*np.linalg.norm(d):return line(p,q)
    h=np.dot(d,d)/(2*perp);c=p+h*n
    a=degrees(atan2(*(p-c)[::-1]))
    b=degrees(atan2(*(q-c)[::-1]))
    sweep=(b-a)%360 if h>0 else -((a-b)%360)
    return arc(c,abs(h),a,a+sweep)

@dataclass
class Biarc:
    edges:tuple
    def ends(self):return self.edges[0].ends()[0],self.edges[-1].ends()[1]
    def tangents(self):return self.edges[0].tangents()[0],self.edges[-1].tangents()[1]

def biarc(p,t0,q,t1,ratio=1.):
    p=np.asarray(p,dtype=float);q=np.asarray(q,dtype=float)
    t0=unit(t0);t1=unit(t1);v=q-p
    g=np.dot(v,t0+ratio*t1)
    denom=g+np.sqrt(g*g+2*ratio*(1-np.dot(t0,t1))*np.dot(v,v))
    if denom<=0:raise ValueError('Opposed biarc tangents')
    d=np.dot(v,v)/denom
    joint=(ratio*(p+d*t0)+(q-ratio*d*t1))/(1+ratio)
    first=tangent_arc(p,t0,joint)
    second=tangent_arc(q,-t1,joint).reverse()
    if np.linalg.norm(first.tangents()[1]-second.tangents()[0])>1e-7:raise ValueError('Biarc tangent mismatch')
    return Biarc((first,second))

def unpack(edges):
    return [piece for edge in edges for piece in (edge.edges if isinstance(edge,Biarc) else [edge])]

