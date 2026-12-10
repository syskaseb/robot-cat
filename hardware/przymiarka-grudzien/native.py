"""Run with FreeCAD's bundled Python, from the package directory."""
from pathlib import Path
import FreeCAD as App
import Mesh, Part

doc=App.openDocument(str(Path("Mruczek-grudzien.FCStd").resolve()),True,True)
assert len(doc.Objects)==454
print("FreeCAD",App.Version()[:3],len(doc.Objects))
for key in ["E19_RearBase","E19_RearLid","E19_ForeLid","NIGHT_INLINE_RL_W044"]:
    s=doc.getObject(key).Shape
    print(key,s.Volume,s.BoundBox,len(s.Solids))
    assert len(s.Solids)==1 and s.isValid()
head=doc.Potylica.Mesh
print("Potylica",head.CountFacets,head.Volume,head.isSolid(),head.BoundBox)
# Mesh.Volume accumulates in single precision. Sum the actual imported
# triangles in double precision, independently of the raw BMS parser.
import math
v,f=head.Topology
def signed(face):
    a,b,c=(v[i] for i in face)
    return a.dot(b.cross(c))/6
vol=math.fsum(map(signed,f))
print('volume from topology',vol)
assert head.isSolid() and abs(vol-141855.857)<.1
assert abs(doc.NIGHT_INLINE_RL_W044.Shape.BoundBox.ZMin-53)<1e-5

def block(x,y,z,dx,dy,dz):
    return Part.makeBox(dx,dy,dz,App.Vector(x,y,z))

# Exact local BRep. Entire sensor and all three pins are inside these regions.
deck=doc.E19_ForeLid.Shape.common(block(-16,-35,164,35,30,20))
sensor=doc.TTP223_touch.Shape
tray=doc.E19_RearLid.Shape.common(block(155,38,154,45,49,26))
population=doc.E19_BUS_population.Shape.Solids
assert len(population)==116
bus=Part.makeCompound([population[i] for i in [99,101,106]])
for a,b in [(deck,sensor),(tray,bus)]:
    assert a.isValid() and a.Volume>0
    dist=a.distToShape(b)[0]
    print('distance',dist)
    assert dist>(.3 if b is sensor else .78)
    assert abs(a.common(b).Volume)<1e-6

# Rigid neighbors of additions during insertion. Test equipment already
# present at the base, before the tray, visor and lid are installed.
regions=[
    (block(62,-88,53,35.5,8.1,29),['E19_RearBase','NIGHT_INLINE_RL_W044']),
    (block(68.75,-89.1,47.55,3.39,10.94,7.95),['E19_RearBase','NIGHT_INLINE_RL_W044']),
    (block(71.5,-87.8,50.8,17.5,7.7,2.2),['E19_RearBase','NIGHT_INLINE_RL_W044']),
    (block(85,-86,44.45,3.5,4,6.75),['E19_RearBase']),
    (block(77,-93.5,59,5.5,5.4,5),['E19_RearBase']),
    (block(-3.4,-34.5,171.4,9,2.6,1.6),['E19_ForeLid'])]
for o in doc.Objects:
    # The Robot group exposes a compound including the test object itself.
    if o.TypeId not in ('Part::Feature','PartDesign::Feature'):continue
    s=o.Shape
    if s.isNull():continue
    bb=s.BoundBox
    nearby=[r for r,exclude in regions if o.Name not in exclude and r.BoundBox.intersect(bb)]
    if not nearby:continue
    for solid in s.Solids:
        tight=solid.optimalBoundingBox(False,False)
        for region in nearby:
            if not region.BoundBox.intersect(tight):continue
            common=region.common(solid)
            print(o.Name,common.Volume)
            assert abs(common.Volume)<1e-6
# The two support lands are intentionally in contact.
base=doc.E19_RearBase.Shape
joint=doc.NIGHT_INLINE_RL_W044.Shape
assert abs(base.Volume-230733.649)<.01
assert abs(base.common(joint).Volume)<1e-6
print('W044 on base: zero overlap')
App.closeDocument(doc.Name)
