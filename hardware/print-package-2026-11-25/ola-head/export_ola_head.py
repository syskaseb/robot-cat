"""Ground and verify the changed first-fit prints."""
from _common import HERE,W,PIN,filesystem_sha
from pathlib import Path
from math import sqrt
import json
import numpy as np
from scipy.spatial.transform import Rotation
import trimesh

ROOT=HERE/"STL"
MATERIAL="PETG"
PARTS={
    "Ola_Cranium":("grafit","tylna krawędź maski do stołu, pysk do góry",
                   ["22_Face","22_Ear_L","22_Ear_R"],
                   "Istniejące boczne i osiowe M2×16. Zachowane łożyska, wpusty i PitchBack.",
                   ["Usuń podpory od wnętrza. Oczyść gniazda wkładek, kanały śrub i kieszenie nakrętek.",
                    "Zmontuj na sucho z istniejącym nośnikiem i plecami głowy. Sprawdź swobodny dostęp śrubokrętem.",
                    "Połóż taśmę w wybranej pętli. Sprawdź ruch ręką przed uruchomieniem."]),
    "Ola_Nose":("ciemny brąz/grafit","kołek do stołu, podeprzyj tylko niewidoczny spód",
                ["22_Nose"],"Kołek i profilowane siodło maski. Klej zgodny z rzeczywistym PETG.",
                ["Sprawdź wsunięcie osiowe na sucho. Usuń ślady podpór ze styku."]),
    "Ola_Iris_Cam":("bursztyn","płaska powierzchnia pierścienia do stołu",
                    ["22_Iris_Cam_L"],"Cienki pierścień w osobnym gnieździe na oprawie kamery.",
                    ["Przymierz przed klejeniem. Klej punktowo po zewnętrznej stronie pierścienia."]),
    "Ola_Iris_ToF":("bursztyn","płaska powierzchnia pierścienia do stołu",
                    ["22_Iris_ToF_R"],"Cienki pierścień w osobnym gnieździe na oprawie ToF.",
                    ["Przymierz przed klejeniem. Klej punktowo po zewnętrznej stronie pierścienia."]),
    "Ola_Insert_Cam":("ciemny grafit","płaski przód do stołu, tunel do góry",
                      ["22_Insert_Cam_L"],"Czarna osłona z prostokątnym oknem pola kamery i krótkim kanałem przeciwodblaskowym.",
                      ["Sprawdź odstęp od soczewki oraz pełne pole kamery.",
                       "Mocuj poza oknem. Nie zalewaj krawędzi strefy optycznej."]),
    "Ola_Insert_ToF":("ciemny grafit","płaski przód do stołu, tunel do góry",
                      ["22_Insert_ToF_R"],"Czarna osłona z kanałem nad oboma oknami ToF.",
                      ["Sprawdź oba fabryczne okna. Klej poza ich wspólnym polem."]),
}
PARTS["Ola_Fore_Collar"]=("grafit poszycia","spodem linii podziału do stołu",["24S_ForeFairing"],
    "Cztery oryginalne sprężyste języki przedniego poszycia. Nasada karku jest jednym elementem z poszyciem.",
    ["Usuń podpory z wnętrza. Przymierz na ramie wraz z ruchomym siodłem i obiema pozycjami taśmy."])
PARTS["Ola_Neck_Sleeve"]=("ciemny grafit","na boku, w orientacji języka bazowego",
    ["24S_NeckFairing"],"Zachowany język siodła yaw. Krótki łuk nad taśmą stanowi część pokrywy.",
    ["Oczyść spód okapu i wycięcie taśmy przed zabudową.", "Sprawdź przymiarkę pokrywy, pełnych śrub oraz taśmy na otwartym korpusie."])
PARTS["Ola_Pitchback"]=("grafit","tylną stroną do stołu, z podparciem okapu",
    ["22_PitchBack"],"Dwie źródłowe śruby i wpusty tyłu czaszki.",
    ["Usuń podpory z obu kanałów śrub oraz spod okapu. Sprawdź oba dostępy narzędziem."])
for side in ("L","R"):
    PARTS["Ola_Ear_Inlay_"+side]=("ciemny ciepły brąz","ukrytym spodem do stołu, na podporach",
        ["22_Ear_Inlay_"+side],"Profilowana wkładka w zagłębieniu ucha, punktowy klej do PETG.",
        ["Przymierz stronę oznaczoną w indeksie, a po oczyszczeniu przyklej do wklęsłego dna."])
for side in ("Cam","ToF"):
    old=PARTS["Ola_Insert_"+side]
    PARTS["Ola_Insert_"+side]=(old[0],"tylną stroną skośnego gniazda do stołu",
        old[2],"Ciemna powieka i oprawa z oknem rzeczywistego sensora. Wsuń z przodu do stopnia maski.",old[4])
    old=PARTS["Ola_Iris_"+side]
    PARTS["Ola_Iris_"+side]=(old[0],"ukrytą stroną ukośnej tęczówki do stołu",
        old[2],"Profilowany pierścień oparty o ciemną oprawę.",old[4])
RETAINED=["22_OpticsCarrier","22_CSI_ParkingClip"]

def publish():
    evidence=json.loads((W/"cranial-parts.json").read_text("utf-8"))
    ROOT.mkdir(exist_ok=True)
    print_rows=[]
    for name,(color,orientation,replaces,mount,work) in PARTS.items():
        model=trimesh.load_mesh(W/(name+".stl"))
        assert model.is_volume and model.body_count==1,(name,model.is_volume,model.body_count)
        assert len(model.faces)==evidence[name]["triangles"]
        # A negative-Y quarter turn sends the front surface to the bed.
        # The mask and nose use the reverse rotation so their visible face
        # points upwards and the retained rear seats meet the bed.
        angle=90. if name in ("Ola_Cranium","Ola_Nose") else -90.
        rot=Rotation.from_euler("y",angle,degrees=True)
        if name=="Ola_Fore_Collar":
            rot=Rotation.identity()
        elif name=="Ola_Neck_Sleeve":
            rot=Rotation.from_euler("x",90.,degrees=True)
        elif name=="Ola_Pitchback":
            rot=Rotation.from_euler("y",90.,degrees=True)
        elif name.startswith(("Ola_Insert_","Ola_Iris_","Ola_Ear_Inlay_")):
            ear="Ear" in name
            normal=np.array((-1.,0. if ear else (.235 if name.endswith("Cam") else -.235),.45 if ear else 0.))
            rot,_=Rotation.align_vectors([[0.,0.,1.]],[normal/np.linalg.norm(normal)])
        model.vertices=rot.apply(model.vertices)
        translation=-model.bounds[0]
        model.vertices+=translation
        out=ROOT/(name+".stl")
        model.export(out)
        check=trimesh.load_mesh(out)
        dropped=0
        if check.area_faces.min()==0.:
            keep=check.area_faces>0.
            dropped=int((~keep).sum())
            check.update_faces(keep)
            check.remove_unreferenced_vertices()
            check.export(out)
            check=trimesh.load_mesh(out)
        assert check.is_volume and check.body_count==1 and len(check.faces)+dropped==evidence[name]["triangles"],name
        assert abs(check.volume-model.volume)<max(.04,abs(model.volume)*.000003),name
        assert np.all(np.bincount(check.edges_unique_inverse)==2),name
        assert abs(check.bounds[0,2])<.0001 and check.area_faces.min()>0.,name
        dims=check.extents
        reservation=dims+[16.,16.,8.]
        assert reservation.max()<256,(name,reservation)
        print_rows.append({"native_name":name,"filename":"STL/"+out.name,"sha256":filesystem_sha(out),
                           "quantity":1,"replaces":["STL/"+x+".stl" for x in replaces],
                           "material":MATERIAL,"color":color,"orientation":orientation,
                           "native_to_bed_rotation_xyzw_and_translation_mm":
                               [rot.as_quat().tolist(),translation.tolist()],
                           "stl_bounding_mm":dims.round(4).tolist(),
                           "envelope_with_allowance_mm":reservation.round(4).tolist(),
                           "brim_mm_per_side":8,"support_height_allowance_mm":8,
                           "resting_z_mm":0.,"triangles":len(check.faces),"watertight":True,"collapsed_zero_area_bed_facets_removed":dropped,
                           "volume_mm3":round(float(check.volume),3),"mounts":mount,"required_ops":work})
    volume=sum(p["volume_mm3"] for p in print_rows)
    report={"source_sha256":PIN,"parts":print_rows,"retained_prints":["STL/"+q+".stl" for q in RETAINED],
            "retired_prints":sorted(p for row in print_rows for p in row["replaces"]),
            "selected_scope":"replacement head, yaw cover and removable fixed fore fairing",
            "changed_part_nominal_full_material_mm3":round(volume,2),
            "changed_part_nominal_full_material_g_at_petg_1p27_g_cm3":round(volume*.00127,2),
            "actual_fit":None,"actual_cut":None,"actual_slack":None,"physical_pass":False}
    (HERE/"head-print-index.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print([(p["native_name"],p["stl_bounding_mm"],p["triangles"]) for p in print_rows],flush=True)

if __name__=="__main__":
    publish()
