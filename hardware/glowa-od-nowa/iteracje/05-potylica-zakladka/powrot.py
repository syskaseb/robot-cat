"""Integral return on the drive side of the yaw sleeve. Loft sections in X/Z.
The front edge is inboard of the pitching cheek; the rear section enters
the existing sleeve. No mounting stock is cut out of either shell.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from mesh_core import clean
def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t**3*(10+t*(-15+6*t))
def liner():
    # The two section rails are lateral distances from the centre plane.
    z=np.array([103.,110.,118.,127.,136.,145.,153.,159.])
    nose=PchipInterpolator(z,[26.5,35.0,41.,47.5,54.4,62.,66.,68.])
    root=PchipInterpolator(z,[48.,62.,70.5,73.,74.,73.7,72.,70.])
    zz=np.linspace(111.4,z[-1],41);u=np.linspace(0,1,33)
    x0=-181.3+2.*ease(144,159,zz)
    xx=x0[:,None]*(1-u)+(-152.6)*u
    blend=ease(-177.,-152.6,xx)
    width=nose(zz)[:,None]*(1-blend)+root(zz)[:,None]*blend
    width-=2.1*ease(144,150,zz)[:,None]*ease(-171.,-160.,xx)
    # Seat the terminal rail inside the measured I4 wall at X=-152.85.
    levels=[111.4,113.5,115.5,118,121,125,128,132,135,138,141,144,147,150,153,156,159]
    outside=[75.81,76.75,77.35,77.78,78.14,78.33,78.33,78.15,77.76,76.62,75.88,74.94,73.98,73.03,72.07,71.12,69.68]
    terminal=PchipInterpolator(levels,outside)(zz)-.72
    width+=(terminal-width[:,-1])[:,None]*ease(-160.2,-152.6,xx)
    Z=np.broadcast_to(zz[:,None],xx.shape)
    # The lower rail threads between the pitch motor at |Y|=44.8 and the
    # moving cheek. It rises again into the existing lower structural rib.
    xb=np.array([-181.3,-177.,-173.5,-170.,-168.,-165.,-162.,-158.,-155.,-152.6])
    zb=PchipInterpolator(xb,[108.1,106.6,105.8,105.7,109.8,110.6,109.6,108.4,109.6,111.1])(xx[0])
    wb=PchipInterpolator(xb,[30.,33.8,38.3,42.1,44.2,49.3,51.,53.,58.6,74.6])(xx[0])
    f=np.linspace(0,1,8,endpoint=False)[:,None]
    xlow=np.broadcast_to(xx[0],(len(f),len(u)))
    zlow=zb+(zz[0]-zb)*f
    wlow=wb+(width[0]-wb)*f
    xx=np.vstack((xlow,xx));width=np.vstack((wlow,width));Z=np.vstack((zlow,Z))
    vertices=np.vstack([np.c_[xx.ravel(),(-width+d).ravel(),Z.ravel()] for d in (0.,3.2)])
    rows,cols=xx.shape;N=xx.size;faces=[]
    def quad(a,b,c,d):faces.extend(((a,b,c),(a,c,d)))
    for j in range(rows-1):
        for i in range(cols-1):
            a=j*cols+i;b=a+1;c=b+cols;d=a+cols
            quad(a,b,c,d);quad(N+d,N+c,N+b,N+a)
    border=list(range(cols))+list(range(2*cols-1,N,cols))+list(range(N-2,N-cols-1,-1))+list(range(N-2*cols,0,-cols))
    for a,b in zip(border,border[1:]+border[:1]):quad(b,a,a+N,b+N)
    return clean(vertices,np.asarray(faces))
