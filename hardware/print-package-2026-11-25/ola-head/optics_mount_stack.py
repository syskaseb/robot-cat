"""Check the selected screw heads/complete mounts against the replacement prints."""
from pathlib import Path
from tempfile import gettempdir
import json
import numpy as np
import trimesh
from head_checks import HERE,W,load_mesh,contact
from head_surface import PIN,to_mf

SRC=Path(gettempdir())/"robot-cat-realistic-muzzle"

def run():
    known=json.loads((W/"native-final-scene-names.json").read_text("utf-8"))
    selected={name:number for number,name in known.items()
              if name.startswith(("D21_CAM_primary_","D21_TOF_primary_","D22_Back_","D22_Root_"))
              and not name.endswith("_Driver")}
    assert len(selected)>=32
    src=np.load(W/"native-final-scene.npz")
    parts={k:load_mesh(W,k) for k in ("Ola_Cranium","Ola_Insert_Cam","Ola_Insert_ToF","Ola_Iris_Cam","Ola_Iris_ToF")}
    report={}
    vertices,triangles,labels=src["verts"],src["faces"],src["ids"]
    for name,id in selected.items():
        ids=triangles[labels==int(id)]
        vertex,faces=np.unique(ids.ravel(),return_inverse=True)
        mesh=trimesh.Trimesh(vertices[vertex],faces.reshape(-1,3),process=False)
        checks={k:contact(m,mesh) for k,m in parts.items()}
        for part,res in checks.items():
            if res['surface_pairs']:
                solid=mesh.copy()
                solid.merge_vertices()
                res['common_mm3']=round((to_mf(solid)^to_mf(parts[part])).volume(),7)
        report[name]=checks
        exposed={p:q for p,q in checks.items() if q["surface_pairs"]}
        if exposed:
            print(name,exposed,flush=True)
    file=HERE/"optics-mount-stack.json"
    file.write_text(json.dumps({"source_sha256":PIN,"assemblies":report,"physical_pass":False},
                               indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    run()
