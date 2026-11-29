"""Preserve all native assembly data except the coordinates of the mask."""
import copy,hashlib,sys,zipfile
from pathlib import Path
import numpy as np
from xml.etree import ElementTree as ET
PIN='b13abc410826fe167a619db5eaa31c048cddc6d075aa5902002b21d8f6e24fd6'
def save(native,base,trial,out):
    if out.exists():raise FileExistsError(out)
    if hashlib.sha256(native.read_bytes()).hexdigest()!=PIN:raise ValueError('I6 SHA-256')
    out.parent.mkdir(exist_ok=True,parents=True)
    with np.load(base/'Maska.npz') as a,np.load(trial/'Maska.npz') as b:
        if not np.array_equal(a['f'],b['f']):raise ValueError('Topology')
        old,new=[np.ascontiguousarray(q['v'],dtype='<f4').tobytes() for q in (a,b)]
    with zipfile.ZipFile(native) as src:
        root=ET.fromstring(src.read('Document.xml'))
        name=root.find("ObjectData/Object[@name='Maska']/Properties/Property[@name='Mesh']/Mesh").get('file')
        blob=src.read(name)
        if blob.count(old)!=1:raise ValueError('Vertex array')
        with zipfile.ZipFile(out,'w') as dst:
            for i in src.infolist():dst.writestr(copy.copy(i),blob.replace(old,new) if i.filename==name else src.read(i))
        with zipfile.ZipFile(out) as dst:
            if dst.testzip() or [n for n in src.namelist() if dst.getinfo(n).CRC!=src.getinfo(n).CRC]!=[name]:raise ValueError('ZIP verification')
if __name__=='__main__':save(*map(Path,sys.argv[1:5]))
