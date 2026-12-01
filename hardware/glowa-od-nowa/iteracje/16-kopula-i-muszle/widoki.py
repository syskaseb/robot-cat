"""Additional camera positions use the assembly's own lights and visibility groups."""
import ast,sys
from pathlib import Path
core=Path(sys.argv.pop(1))
code=core.read_text(encoding="utf8")
scene=(core.parent/'inspect_scene.py').read_text(encoding='utf8')
function=next(n for n in ast.parse(scene).body if isinstance(n,ast.FunctionDef) and n.name=='classify')
code=code.replace("ren.AddActor(act)","ren.AddActor(act);return act")
code=code.replace("records={}",ast.get_source_segment(scene,function)+"\nrecords={};actors={}")
code=code.replace("actor(vv,ff,cc);records","actors[n]=actor(vv,ff,cc);records")
code=code.replace("anchors={}","poses.update({'tyl':[1,0,0],'sama-glowa-front':[-1,0,0], 'obrys-front':[-1,0,0]});anchors={}")
code=code.replace("        whole=n=='caly-kot'", """        for name,ac in actors.items():
            visible=True
            if n=='sama-glowa-front':
                visible=classify(name)!='fixed'
            if n=='obrys-front':
                visible=name in ('Maska','Potylica')
            ac.SetVisibility(visible)
        whole=n=='caly-kot'""")
exec(compile(code,str(core),"exec"))
