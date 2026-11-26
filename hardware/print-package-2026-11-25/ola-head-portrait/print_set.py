"""Export the revised STLs and link the inherited parts to the pinned set."""
import json
from pathlib import PurePosixPath

from sculpt import BASE, HERE, WORK
from assemble import COLORS
from _common import filesystem_sha
import export_ola_head as original

def publish():
    native=json.loads((HERE/"native-head-readback.json").read_text())
    assert filesystem_sha(HERE/native["native_file"])==native["sha256"]
    original.W=WORK
    original.ROOT=HERE/"STL"
    original.HERE=WORK
    original.PARTS={n:p for n,p in original.PARTS.items() if n in COLORS}
    (WORK/"cranial-parts.json").write_bytes((WORK/"parts.json").read_bytes())
    original.publish()
    draft=json.loads((WORK/"head-print-index.json").read_text(encoding="utf-8"))
    before=json.loads((BASE/"head-print-index.json").read_text(encoding="utf-8"))
    changed={p["native_name"]:p for p in draft["parts"]}
    previous=WORK.with_name("ola-portrait-c07941ad")/"head-print-index.json"
    prior_rows={p["native_name"]:p for p in json.loads(previous.read_text(encoding="utf-8"))["parts"]}
    last=WORK.with_name("ola-portrait-7f4853ef")/"head-print-index.json"
    last_rows={p["native_name"]:p for p in json.loads(last.read_text(encoding="utf-8"))["parts"]}
    previous_revision=WORK.with_name("ola-portrait-93c5875b")/"head-print-index.json"
    previous_geometry={p["native_name"]:p["sha256"] for p in json.loads(previous_revision.read_text(encoding="utf-8"))["parts"]}
    filaments={
        "Ola_Cranium":"matowy ciemny grafit neutralny",
        "Ola_Nose":"ciemny brąz z odcieniem brązu metalicznego",
        "Ola_Ear_Inlay_L":"ciepły brąz prawie czarny",
        "Ola_Ear_Inlay_R":"ciepły brąz prawie czarny",
        "Ola_Insert_Cam":"matowy grafit prawie czarny",
        "Ola_Insert_ToF":"matowy grafit prawie czarny",
        "Ola_Iris_Cam":"przygaszony złotobrązowy bursztyn",
        "Ola_Iris_ToF":"przygaszony złotobrązowy bursztyn",
    }
    parts=[]
    for prior in before["parts"]:
        name=prior["native_name"]
        if name in changed:
            row=changed[name]
            row.update(status="revised",replaces=str(PurePosixPath("../ola-head")/prior["filename"]),
                       color=filaments[name], preview_rgb=list(COLORS[name]))
        else:
            row=dict(prior)
            row.update(status="inherited",filename=str(PurePosixPath("../ola-head")/prior["filename"]))
        prev=prior_rows[name]
        row["geometry_vs_c07941ad"]="identical" if row["sha256"]==prev["sha256"] else "updated"
        row["preview_palette_vs_c07941ad"]="identical" if row.get("preview_rgb")==prev.get("preview_rgb") else "updated"
        row["geometry_vs_7f4853ef"]="identical" if row["sha256"]==last_rows[name]["sha256"] else "updated"
        row["geometry_vs_93c5875b"]="identical" if row["sha256"]==previous_geometry[name] else "updated"
        assert filesystem_sha(HERE/row["filename"])==row["sha256"]
        assert max(row["envelope_with_allowance_mm"])<256.
        parts.append(row)
    retained=[str(PurePosixPath("..")/n) for n in before["retained_prints"]]
    assert all((HERE/n).is_file() for n in retained)
    result={"native_sha256":native["sha256"],"source_sha256":native["source_sha256"],
            "parts":parts,"retained_prints":retained,"replacement_count":len(changed),
            "physical_pass":False}
    (HERE/"head-print-index.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")

if __name__=="__main__":
    publish()
