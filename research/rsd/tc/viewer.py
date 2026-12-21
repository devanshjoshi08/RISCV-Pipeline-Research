"""Assemble a small, entirely local comparative viewer from the checked rows."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'admission'))
from score import read,cases
def measurements():
    result=[]
    for (g,m,p),t in sorted(cases().items()):
        if g=='patterns':continue
        for policy in ('ordinary','exit','back'):
            a,b=[t[policy,j] for j in ('30','38')]
            result.append([p,g,m,policy,*[int(q[k]) for k in ('cycles','direction_miss') for q in (a,b)]])
    assert len(result)==405
    return result
def create():
    gsm=read('memory/intervention')
    assert len(gsm)==15
    payload=json.dumps({'runs':measurements(),'gsm':gsm},ensure_ascii=True,separators=(',',':'))
    assert '</' not in payload
    print((root/'viewer.template').read_text().replace('/*DATA*/',payload),end='')
if __name__=='__main__':create()
