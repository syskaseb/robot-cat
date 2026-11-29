from pathlib import Path
import sys,json,numpy as np
from pomiary import silhouette
from pomiar import solid
def run(old,new,out):
    data={}
    for name,folder in [('I11',old),('I12',new)]:
        mesh=np.load(folder/'Maska.npz');v=mesh['v'];f=mesh['f'];m=solid(folder/'Maska.npz')
        data[name]={'duzy_skos_dol_px':{x:silhouette(v,f,x)[0] for x in [302,305,308,310,312,314,316,338,342,346]},'rozdzial_X_przod_mm':{y:[m.ray_cast([-370,y,z],[-220,y,z])[0].position[0] for z in [133,135,137,139,141,143]] for y in [0,-7,7]}}
    data['najwieksza_zmiana_dolu_px']=max(abs(z-data['I12']['duzy_skos_dol_px'][x]) for x,z in data['I11']['duzy_skos_dol_px'].items())
    out.write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
