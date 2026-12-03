"""Use the native materials and full visible robot. Two unchanged studio lights
show both occipital profiles at the same camera and scale for each document."""
from pathlib import Path
import sys
core=Path(sys.argv.pop(1));code=core.read_text('utf8')
start=code.index('poses={');end=code.index('anchors={}',start)
code=code[:start]+"poses={'kark':[.90,-.35,.16],'kark2':[.90,.35,.16],'tyl':[1,0,0]}\n"+code[end:]
code=code.replace("if light=='boczne' and n not in ('front','skos-tof','skos-kamera'):continue","")
code=code[:code.index('def board(')]+"\nprint('rendered',out,flush=True)\n"
exec(compile(code,str(core),'exec'))
