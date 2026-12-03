"""Use the verified bed transform and eight printed donors from N/J."""
from pathlib import Path
import json
import sys
import zipfile
from wydaj_maske import export,sha,write_json
def run(base_n,read_n,native,read,desired,dest):
    old=json.loads((base_n/'komplet.json').read_text('utf8'))
    base_native=base_n/'Glowa-Oli-N.FCStd'
    assert sha(base_native)==old['FCStd_SHA256']
    with zipfile.ZipFile(base_native) as before, zipfile.ZipFile(native) as after:
        assert before.namelist()==after.namelist()
        fields=[k for k in before.namelist() if before.getinfo(k).CRC!=after.getinfo(k).CRC]
        assert set(fields)<=set(['MeshKernel2.bms','I10_Maska_kolor']) and 'MeshKernel2.bms' in fields
    base_j=base_n.parent/'19-skron-i-potylica'
    export(base_j,read_n,native,read,desired,dest)
    path=dest/'komplet.json'
    new=json.loads(path.read_text('utf8'))
    new['N_SHA256']=old['FCStd_SHA256']
    new['pola_zmienione_od_N']=fields
    for name,row in new['wydruki'].items():
        if name!='Maska':
            assert row['STL_SHA256']==old['wydruki'][name]['STL_SHA256']
            row['geometria_native_N_identyczna']=True
    write_json(path,new)
if __name__=='__main__':run(*map(Path,sys.argv[1:7]))
