"""Write the native FreeCAD rigid placement in the actual document coordinate frame."""
from pathlib import Path
import sys
import FreeCAD as App
from pysk import MOVE,PIVOT,ANGLE
def run(out):
    doc=App.newDocument('Polozenie')
    obj=doc.addObject('Mesh::Feature','Polozenie_nosa')
    obj.Placement=App.Placement(App.Vector(*MOVE),App.Rotation(App.Vector(0,1,0),ANGLE),App.Vector(*PIVOT))
    doc.recompute();doc.saveAs(str(out.resolve()));App.closeDocument(doc.Name)
if __name__=='__main__':run(Path(sys.argv[1]))
