"""Reopen the four prints and the FCStd, including the neighbor table."""
from pack import target, parts, wire
from motion import sweep
from model import *
from scipy.spatial import cKDTree
import hashlib

def print_mesh(name):
    raw=open(name+'.stl','rb').read()
    assert len(raw)==84+50*struct.unpack_from('<I',raw,80)[0]
    b=tm.load(io.BytesIO(raw),file_type='stl')
    assert b.is_volume and b.area_faces.min()>0
    allowance=b.extents+[16,16,8]
    assert max(allowance)<256
    if name=='Potylica':
        v=b.vertices
        b.vertices=np.c_[v[:,2]-232.6710205078125,v[:,1],186-v[:,0]]
    else:
        b.apply_translation(bounds(shape(parts[name][0]))[0])
    m=manifold(b)
    assert m.status()==md.Error.NoError
    shells=m.decompose()
    assert sum(x.volume()>0 for x in shells)==1
    assert len(shells)==(2 if name=='Podstawa' else 1)
    if name=='Podstawa':
        assert abs(min(x.volume() for x in shells)+.296285)<.0001
    print(name,len(b.faces),b.volume,allowance,hashlib.sha256(raw).hexdigest())
    return m

def gap(a,b,d):
    assert (a^b).is_empty()
    measured=a.min_gap(b,10)
    print(round(measured,5),end=' ',flush=True)
    assert measured>=d-1e-4

def body_checks():
    deck=print_mesh('24S_FrontServiceDeck')
    tray=print_mesh('Taca')
    base=print_mesh('Podstawa')
    collar=manifold(localmesh('Kolnierz_staly'))
    print('TTP: deck, collar')
    gap(deck,block([-11,-30,169.9],[14,-10,210]),.32)
    gap(collar,block([-11,-30,150],[14,-10,177.9]),.24)
    assert abs((deck^collar).volume())<1e-6
    assert abs((deck^manifold(localmesh('H19_FrontFrame_Print'))).volume())<1e-6
    print('\nW044: rail, W045, exits, tray')
    w=block([62,-88,53],[97.5,-79.9,82])
    assert abs((base^w).volume())<1e-5
    gap(base,block([62,-88,53.2],[97.5,-79.9,82]),.15)
    gap(w,block([62,-78,48.2],[97.5,-69.9,57.1]),1.9)
    for x in [47,97.5]:
        gap(base,block([x,-86,55],[x+15,-82,60]),3)
    # First 20 mm of tray removal are vertical. Inverse sweep of W044.
    gap(tray,block([62,-88,33],[97.5,-79.9,61.9]),2)
    # Tongue through the open channel under the added bridge. Leave W045
    # out until the tongue is through. Check the center band and free head.
    print('\nW044: strap channel, return, head clearance')
    gap(base,block([78.5,-92,49.25],[81,-78,50.25]),.45)
    gap(base,block([78.5,-79.75,49],[81,-78.75,63]),.3)
    gap(base,block([77,-93.5,59],[82.5,-88.1,64]),3)
    gap(tray,block([77,-93.5,39],[82.5,-88.1,64]),2)
    # For all subsequent path segments dz>=20, about (197,0,59).
    # At non-negative tilt the lowest bound is at the greatest X.
    lo_x,_,lo_z,hi_x,_,_=tray.bounding_box()
    assert lo_z<59 and lo_x<197<hi_x
    tray_floor=lo_z+20-(hi_x-197)*np.sin(np.deg2rad(16))
    print('inclined tray lower Z',tray_floor)
    assert tray_floor>74
    gap(collar,block([-3.4,-34.5,145],[5.6,-31.9,173]),.1)
    print('\nBUS: vertical insertion of the three terminals')
    pins=list(solids(shape('E19_BUS_population')))
    assert len(pins)==116
    closest=10
    for i,pin in enumerate(pins):
        regions=[pin]
        if i in (10,17):
            # Broad connector housings above narrower through-hole leads.
            regions=[]
            for a,b in [(160,163.5),(163.5,167),(167,177)]:
                regions.extend(solids(boolean(pin,box([150,60,a],[200,90,b]))))
            assert abs(sum(map(volume,regions))-volume(pin))<.001
        for region in regions:
            lo,hi=bounds(region)
            swept=block(lo,hi+[0,0,20])
            if i in (99,101,106):
                gap(tray,swept,.78)
            closest=min(closest,tray.min_gap(swept,2))
    print('all 116, conservative envelope',closest)
    assert closest>.07
    # The closest unchanged pin is adjacent to a rounded screw boss.
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    lo,hi=bounds(pins[93])
    with zipfile.ZipFile(target) as saved:
        near=boolean(shape('E19_RearLid',saved),box(lo-1.6,hi+1.6))
    dist=BRepExtrema_DistShapeShape(near,pins[93])
    assert dist.IsDone() and dist.Value()>.17
    print('pin 93, seated BRep',dist.Value())

def assembly():
    with zipfile.ZipFile(target) as saved:
        assert saved.testzip() is None and saved.namelist()==z.namelist()
        changed={i for i in saved.namelist() if saved.getinfo(i).CRC!=z.getinfo(i).CRC}
        print(changed)
        assert changed=={'Document.xml','MeshKernel7.bms',wire+'.Shape.brp',
                         *(key+'.Shape.brp' for key,_ in parts.values())}
        assert np.allclose(bounds(shape(wire,saved)),[[62,-88,53],[97.5,-79.9,61.9]])
        b,a=mesh(saved)
        assert b.is_volume
        for j in range(3):
            adjacent=a[a[:,3+j],:3]
            assert ((adjacent==a[:,(j+1)%3,None]) &
                    (np.roll(adjacent,-1,axis=1)==a[:,j,None])).any(axis=1).all()
        head=print_mesh('Potylica')
        points=head.to_mesh64().vert_properties[:,:3]
        assert cKDTree(points).query(b.vertices)[0].max()<2e-5
        assert abs(head.volume()-b.volume)<.01
        sweep(head)
        sweep(manifold(b))

if __name__=='__main__':
    body_checks()
    assembly()
