from pathlib import Path
import json,sys
def run(pkg,new,out):
    work=pkg/'iteracje';base=work/'04-oczodol-poduszka'
    sys.path.insert(0,str(work/'03-poduszki-broda'))
    from pomiar_cienia import compare
    data=compare(base/'STL',base/'STL',base/'widoki',new)
    for row in data:row['I4']=row.pop('I2');row['I5']=row.pop('I3')
    out.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
