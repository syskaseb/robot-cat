"""Read native object placements and key groups from the final FreeCAD assembly."""
import hashlib,json,sys
from pathlib import Path
import FreeCAD as A
def run(native,out):
    doc=A.openDocument(str(native.resolve()))
    objects={}
    for key in ('Maska','Nos','Rygiel_nosa','Oko_Cam','Oko_ToF','Potylica','Oslona_Yaw','D21_ToF','D21_Camera_OEM'):
        obj=doc.getObject(key)
        mat=obj.getGlobalPlacement().toMatrix()
        objects[key]=[list(mat.A[4*i:4*i+4]) for i in range(4)]
    out.write_text(json.dumps(dict(plik=native.name,sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
                             macierze_obiektu_do_zlozenia=objects),indent=2),encoding='utf8')
    A.closeDocument(doc.Name)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
