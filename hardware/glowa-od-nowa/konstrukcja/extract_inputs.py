"""Extract the stock geometry used by the model and checks from the versioned V45 assembly."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json,sys,zipfile
import numpy as np
import FreeCAD as A

def extract(source,out):
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source) as f:gui=ET.fromstring(f.read('GuiDocument.xml'))
    visible={p.get('name') for p in gui.iter('ViewProvider') if p.find(".//Property[@name='Visibility']/Bool") is not None and p.find(".//Property[@name='Visibility']/Bool").get('value') in ('true','1')}
    d=A.openDocument(str(source));manifest={};wires={}
    mechanics=('D21_Carrier','CF17_PI_PRIMARY_CSI','Pi_components_and_cooling','F19_Field_MG_pitch','F19_Field_MG_yaw')
    for o in d.Objects:
        n=o.Name
        if n in ('D21_ToF_Lead_Prototype','D22_FFC_Moving_Trace','D22_FFC_Parked_Trace'):
            wires[n]=[dict(start=list(e.valueAt(e.FirstParameter)),end=list(e.valueAt(e.LastParameter)),length=e.Length) for e in o.Shape.Edges]
        if n not in visible and n not in mechanics:continue
        if 'Mesh' in o.PropertiesList:v,f=o.Mesh.Topology
        elif 'Shape' in o.PropertiesList and not o.Shape.isNull():v,f=o.Shape.tessellate(.12)
        else:continue
        if not f:continue
        v=np.array([tuple(p) for p in v],dtype='f');f=np.asarray(f,dtype='i')
        bounds=v.min(0),v.max(0)
        manifest[n]=[n in visible,len(f),bounds[0].tolist(),bounds[1].tolist()]
        if n in mechanics or n.startswith(('Ola','D21','D22')) or bounds[0][0]<-80 and bounds[1][2]>50:
            np.savez_compressed(out/(n+'.npz'),v=v,f=f)
        if n in ('D21_Camera_OEM','D21_ToF'):
            vs=[];counts=[]
            for solid in o.Shape.Solids:
                vertices,_=solid.tessellate(.06)
                if vertices:vs.extend(tuple(vv) for vv in vertices);counts.append(len(vertices))
            np.savez_compressed(out/(n+'-solids.npz'),v=np.asarray(vs,dtype='f'),counts=counts)
    (out/'manifest.json').write_text(json.dumps(manifest),encoding='utf8')
    (out/'koncowki.json').write_text(json.dumps(wires),encoding='utf8')
    A.closeDocument(d.Name)

if __name__=='__main__':extract(*map(Path,sys.argv[1:3]))
