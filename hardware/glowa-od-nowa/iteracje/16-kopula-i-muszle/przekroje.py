"""Compare measured lip-to-lip recess and physical wall separately in horizontal sections."""
from pathlib import Path
import numpy as np,json,sys
def measure(row):
    points=np.array([[p['Y'],p['przod_X']] for p in row['probki']])
    def from_line(a,b,pts):
        d=b-a
        return (d[0]*(pts[:,1]-a[1])-d[1]*(pts[:,0]-a[0]))*np.sign(d[0])/np.linalg.norm(d)
    m=len(points)//3
    d=from_line(points[0],points[-1],points)
    i=np.argmin(d[:m]);j=len(d)-m+np.argmin(d[-m:])
    depth=max(0.,max(from_line(points[i],points[j],points[i:j+1])))
    return dict(strona=row['strona'],od_czubka=row['wysokosc_od_czubka_do_korony'],Z=row['Z'],glebokosc_wneki_mm=float(depth),kotwy_YX=points[[i,j]].tolist())
if __name__=='__main__':
    source,out=map(Path,sys.argv[1:]);out.write_text(json.dumps([measure(s) for s in json.loads(source.read_text('utf8'))],indent=2),encoding='utf8')
