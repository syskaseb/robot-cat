from build import *
from OCP.gp import gp_Vec

target='Mruczek-grudzien.FCStd'
def pack():
    xml=z.read('Document.xml')
    start=xml.index(f'<Object name="{wire}">'.encode())
    end=xml.index(b'</Object>',start)
    before=prop(objects[wire],'Placement').get('Pz').encode()
    assert xml[start:end].count(before)==1
    xml=xml[:start]+xml[start:end].replace(before,b'-24.0000000000000000')+xml[end:]
    t=gp_Trsf()
    t.SetTranslation(gp_Vec(0,0,4.8))
    moved=shape(wire).Moved(TopLoc_Location(t))
    replace={'Document.xml':xml,'MeshKernel7.bms':Path('head.bms').read_bytes(),
             wire+'.Shape.brp':brep(moved)}
    for key,_ in parts.values():
        replace[key+'.Shape.brp']=Path(key+'.brp').read_bytes()
    assert replace.keys()<=set(z.namelist())
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as out:
        for i in z.namelist():
            out.writestr(i,replace[i] if i in replace else z.read(i))
    with zipfile.ZipFile(target) as saved:
        assert saved.testzip() is None
        print(target,len(saved.namelist()),Path(target).stat().st_size)

if __name__=='__main__':pack()
