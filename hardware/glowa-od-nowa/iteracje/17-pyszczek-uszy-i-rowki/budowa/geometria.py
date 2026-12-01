import numpy as np

def ease(t):
    t=np.clip(t,0.,1.);return t**3*(10+t*(-15+6*t))
