"""Use the assembly renderer's exact scene, with one additional rear and head-only front."""
import sys
from pathlib import Path
core=Path(sys.argv.pop(1));code=core.read_text(encoding='utf8')
code=code.replace('ren.AddActor(act)','ren.AddActor(act);return act').replace('records={}','records={};actors={}').replace('actor(vv,ff,cc);records','actors[n]=actor(vv,ff,cc);records')
code=code.replace('anchors={}',"poses.update({'tyl':[1,0,0],'sama-glowa-front':[-1,0,0]});anchors={}")
code=code.replace("        whole=n=='caly-kot'", """        for name,ac in actors.items():
            ac.SetVisibility(n!='sama-glowa-front' or name in ('Maska','Potylica','Nos','Oko_Cam','Oko_ToF','Jarzmo','Rygiel_nosa','Kolnierz_staly','Oslona_Yaw') or name.startswith(('D21_','Pololu_')))
        whole=n=='caly-kot'""")
exec(compile(code,str(core),'exec'))
