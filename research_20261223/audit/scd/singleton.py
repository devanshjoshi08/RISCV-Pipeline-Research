"""A static GS control-flow witness. No model or third-party code."""
from fractions import Fraction as F
import csv,sys
def check(width=32,S=48,J=8192,m=2000):
    r=S*(S+1)-10
    w=1;d=0;kept=0;clock=0;rare=0;ordinary=[]
    records=[]
    while d<3+S*(S+1)+1:
        # d counts committed generated tokens. 0=start,1,2=shape.
        # For 3<=d<3+S(S+1), all slots are ordinary except d-3==S mod S+1.
        normal=3<=d<3+S*(S+1) and (d-3)%(S+1)<S
        fresh=(not kept)
        if w==1:
            c=1
            if normal:ordinary.append((d,clock))
        elif fresh:
            # Select the event where the first fresh random guess is rejected.
            # A forced separator always rejects guesses from the data vocabulary.
            if normal:rare+=1
            c=1
        else:
            assert kept>=w-1
            # All retained proposal vectors are exactly equal to the current
            # law because they depend only on absolute position.
            c=w
        records.append((d,w,kept,c,int(normal),clock))
        kept=min(w-c,width-1)
        if w>1:clock+=c
        w=min(width,r-d)if 3<=d<r else 1
        d+=c
    assert ordinary[0][0]==3
    suffix=ordinary[1:]
    assert len(set(i for _,i in suffix))==1 and len(suffix)==10
    assert suffix[0][0]==2344 and suffix[-1][0]==2353
    event=(1-F(1,J))**rare
    honest=F(1,m)**(len(suffix)-1)
    print('fresh random rejection requirements',rare,'shared row',suffix[0][1],'ordinary positions',[i for i,j in suffix],file=sys.stderr)
    print('event lower bound',float(event),'direct event probability',float(honest),'TV lower bound',float(event-honest),file=sys.stderr)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['committed','width','old_suffix_before_clamp','commit','normal','random_row0_absolute'])
    out.writerows(records)
if __name__=='__main__':check()
