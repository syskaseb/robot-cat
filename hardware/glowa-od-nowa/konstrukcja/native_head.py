"""FreeCAD 1.1, Python console without GUI. The head and its mechanism are self-contained.
Only the visible stock assembly is embedded. The archive neither needs an external document nor repeats older variants."""
from pathlib import Path
import json,sys,zipfile,copy,os,tempfile
from xml.etree import ElementTree as ET
import FreeCAD as A,Part,Mesh,Sketcher
from FreeCAD import Vector as V
src_file,parts,param_file,dest=map(Path,sys.argv[1:5]);dest.parent.mkdir(exist_ok=True,parents=True)
A.ParamGet('User parameter:BaseApp/Preferences/Document').SetBool('CreateBackupFiles',False)
par=json.loads(param_file.read_text(encoding='utf8'))
with zipfile.ZipFile(src_file) as archive:ui=ET.fromstring(archive.read('GuiDocument.xml'))
providers={p.get('name'):p for p in ui.iter('ViewProvider')}
def visible(p):
 b=p.find(".//Property[@name='Visibility']/Bool");return b is not None and b.get('value') in ('true','1')
source=A.openDocument(str(src_file));d=A.newDocument('Glowa_z_planszy')
d.Label='Mruczek | głowa z planszy Oli'
def group(n,title):
 g=d.addObject('App::DocumentObjectGroup',n);g.Label=title;return g
prints=group('Druki','01  Części do druku');opt=group('Optyka','02  Moduły i ich rzeczywiste mocowania');mechanism=group('Mechanizm','03  Dwie osie, szyja i osadzenie')
body=group('Robot','04  Korpus WAVEGO | części źródłowe');sketches=group('Szkice','05  Szkice wymiarowe | widok opcjonalny')
replaced={'Ola_Cranium','Ola_Pitchback','Ola_Nose','Ola_Iris_Cam','Ola_Iris_ToF','Ola_Insert_Cam','Ola_Insert_ToF','Ola_Ear_Inlay_L','Ola_Ear_Inlay_R','D21_Carrier'}
if (parts/'Oslona_Yaw.stl').exists():replaced.add('Ola_Neck_Sleeve')
if (parts/'Kolnierz_staly.stl').exists():replaced.add('Ola_Fore_Collar')
borrowed={};links=[];colors={};hidden=[]
for f in sorted(parts.glob('*.stl')):
 n=f.stem;o=d.addObject('Mesh::Feature',n);o.Mesh=Mesh.Mesh(str(f));prints.addObject(o)
 colors[n]='Ola_Nose' if n=='Nos' else 'Ola_Insert_Cam' if n.startswith('Oko_') else 'Ola_Cranium'
 if n=='Kolnierz_staly':colors[n]='Ola_Fore_Collar'
 if n=='Oslona_Yaw':colors[n]='Ola_Neck_Sleeve'
 o.addProperty('App::PropertyString','Uklad','Projekt');o.Uklad='mm | przód -X, pion +Z'
for n,p in providers.items():
 if not visible(p) or n in replaced:continue
 s=source.getObject(n)
 if not s or not ('Mesh' in s.PropertiesList or 'Shape' in s.PropertiesList):continue
 moved=n in par['pozowanie']
 local=moved or n.startswith(('PITCH_','YAW_','MG92B_Head','Yaw608','Pitch688','D19D_Yaw','D22_CSI','Ola_Neck_Sleeve','Ola_Fore_Collar','H19_FrontFrame','D24_FrontLowerShroud'))
 mat=A.Matrix()
 if moved:
     for i,row in enumerate(par['pozowanie'][n]):
         for j,val in enumerate(row):setattr(mat,f'A{i+1}{j+1}',val)
 if 'Mesh' in s.PropertiesList:
     o=d.addObject('Mesh::Feature',n);m=s.Mesh.copy()
     if moved:m.transform(mat)
     o.Mesh=m
 else:
     sh=s.Shape.copy()
     if moved:sh.Placement=A.Placement(mat).multiply(sh.Placement)
     o=d.addObject('Part::Feature',n);o.Shape=sh
 o.Label=s.Label;(opt if moved else mechanism if local else body).addObject(o);borrowed[o.Name]=n
for name,items in par['szkice'].items():
 sk=d.addObject('Sketcher::SketchObject','Szkic_'+name);sk.Label=name.replace('_',' ');sketches.addObject(sk)
 plane=par['plaszczyzny'][name]
 if plane=='YZ':sk.Placement=A.Placement(V(0,0,0),A.Rotation(V(1,1,1),120))
 else:sk.Placement=A.Placement(V(0,0,0),A.Rotation(V(1,0,0),90))
 sk.addProperty('App::PropertyString','Osie','Projekt');sk.Osie=plane
 for e in items:
    pts=[V(x,y,0) for x,y in e['punkty']]
    if e['rodzaj']=='line':g=Part.LineSegment(*pts)
    elif e['rodzaj']=='arc':g=Part.Arc(*pts)
    else:raise ValueError(e['rodzaj'])
    idx=sk.addGeometry(g,False)
    sk.addConstraint(Sketcher.Constraint('Block',idx))
 hidden.append(sk.Name)
meas=d.addObject('App::FeaturePython','Wymiary');sketches.addObject(meas)
for key,val in [('SkalaFront',par['SF']),('SkalaBok',par['SS']),('RozstawOczu',80.),('SzerokoscPoliczkow',48.838*par['SF']),('DlugoscCSI',300.),('OdcinekWolnyCSI',290.)]:
 meas.addProperty('App::PropertyLength',key,'Wymiary');setattr(meas,key,val)
meas.addProperty('App::PropertyString','Zrodlo','Wymiary');meas.Zrodlo='ROBOT - KOT.pdf, s. 6, panel WYMIARY, xref 86'
d.recompute()
# Assemble appearance data from the same source before publishing the file.
stage=dest.with_name('zapis-tymczasowy.FCStd')
d.saveAs(str(stage));print('saved',len(d.Objects),len(links),'external body links',flush=True)
A.closeDocument(d.Name);A.closeDocument(source.Name)
def prop_view(n,is_visible=True):
 p=ET.Element('ViewProvider',name=n);ps=ET.SubElement(p,'Properties',Count='1',TransientCount='0')
 q=ET.SubElement(ps,'Property',name='Visibility',type='App::PropertyBool');ET.SubElement(q,'Bool',value='true' if is_visible else 'false');return p
def node_for(template,n):
 p=copy.deepcopy(providers[template]);p.set('name',n);return p
new_ui=ET.Element('Document',ui.attrib);ET.SubElement(new_ui,'Expand')
views=ET.SubElement(new_ui,'ViewProviderData');payload={}
for n in borrowed:views.append(node_for(borrowed[n],n))
for n,t in colors.items():views.append(node_for(t,n))
for n in links+['Druki','Optyka','Mechanizm','Robot']:views.append(prop_view(n))
for n in hidden+['Szkice','Wymiary']:views.append(prop_view(n,False))
views.set('Count',str(len(views)))
# Save the whole robot in its neutral pose, with the nose facing screen left.
import math
eye=V(-.66,-.705,.26);eye.normalize();up=V(0,0,1)
right=up.cross(eye);right.normalize();view_up=eye.cross(right)
rotation=A.Rotation(right,view_up,eye,'ZXY')
target=V(-8,0,55);pos=target+eye*850
axis=rotation.Axis
cam=ET.SubElement(new_ui,'Camera')
cam.set('settings',f'OrthographicCamera {{\n position {pos.x} {pos.y} {pos.z}\n orientation {axis.x} {axis.y} {axis.z} {rotation.Angle}\n nearDistance 60\n farDistance 1700\n focalDistance 850\n height 600\n}}')
for a in views.iter():
 if a.get('file'):payload[a.get('file')]=True
published=dest.with_name(dest.name+'.new')
with zipfile.ZipFile(stage) as raw,zipfile.ZipFile(src_file) as src,zipfile.ZipFile(published,'w',zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as out:
 names=set(raw.namelist())
 for n in raw.namelist():
    if n!='GuiDocument.xml':out.writestr(n,raw.read(n))
 out.writestr('GuiDocument.xml',ET.tostring(new_ui,encoding='utf-8',xml_declaration=True))
 for n in src.namelist():
    if n in payload and n not in names:out.writestr(n,src.read(n))
with zipfile.ZipFile(published) as check:
 if check.testzip() is not None:raise IOError('Uszkodzony zapis')
os.replace(published,dest)
stage.unlink()
print(str(dest),dest.stat().st_size,flush=True)


