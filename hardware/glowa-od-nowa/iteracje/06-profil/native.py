"""Repack only the two skins and two rigid poses. Preserve the other assembly payloads."""
import copy,hashlib,re,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
PIN='4573aeae62587586ad0512ce569db2833e09ab4ade8aa3c5bce1e5beb047be49'
def mesh_file(xml,name):
    return ET.fromstring(xml).find(f"ObjectData/Object[@name='{name}']/Properties/Property[@name='Mesh']/Mesh").get('file')
def save(model,base,trial,out):
    if out.exists():raise FileExistsError(out)
    if hashlib.sha256(model.read_bytes()).hexdigest()!=PIN:raise ValueError('I5 SHA-256')
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(model) as src,zipfile.ZipFile(trial/'panel.FCStd') as panel,zipfile.ZipFile(trial/'poza.FCStd') as pose:
        xml=src.read('Document.xml');replacement=re.search(rb'<PropertyPlacement\b[^<>]*/>',pose.read('Document.xml')).group()
        header,body=xml.split(b'<ObjectData ',1)
        for name in ('Nos','Rygiel_nosa'):
            pattern=rb'(<Object\s+name="'+name.encode()+rb'"[^>]*>)(.*?)(</Object>)'
            def apply(m):
                content,n=re.subn(rb'<PropertyPlacement\b[^<>]*/>',replacement,m[2])
                if n!=1:raise ValueError(name)
                return m[1]+content+m[3]
            body,n=re.subn(pattern,apply,body,flags=re.S)
            if n!=1:raise ValueError(name)
        changes={'Document.xml':header+b'<ObjectData '+body,mesh_file(xml,'Maska'):panel.read(mesh_file(panel.read('Document.xml'),'Maska'))}
        key=mesh_file(xml,'Potylica');blob=src.read(key)
        with np.load(base/'Potylica.npz') as a,np.load(trial/'Potylica.npz') as b:
            if not np.array_equal(a['f'],b['f']):raise ValueError(key)
            old,new=(np.ascontiguousarray(q['v'],dtype='<f4').tobytes() for q in [a,b])
            if blob.count(old)!=1:raise ValueError(key)
            changes[key]=blob.replace(old,new)
        with zipfile.ZipFile(out,'w') as dst:
            for i in src.infolist():dst.writestr(copy.copy(i),changes[i.filename] if i.filename in changes else src.read(i))
        with zipfile.ZipFile(out) as dst:
            if dst.testzip() or set(changes)!={n for n in dst.namelist() if dst.getinfo(n).CRC!=src.getinfo(n).CRC}:raise ValueError('CRC')
if __name__=='__main__':save(*map(Path,sys.argv[1:5]))
