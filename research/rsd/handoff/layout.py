"""Vector layout for the single-page brief and review packet."""
from pathlib import Path
import os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
HOME=Path(__file__).resolve().parent
BASE=HOME.parent
OUT=BASE.parents[1]/'output/pdf'
OUT.mkdir(exist_ok=True,parents=True)
F=Path(os.environ.get('HANDOFF_FONTS','/System/Library/Fonts/Supplemental'))
for k,v in [('r','Arial'),('b','Arial Bold'),('s','Georgia'),('sb','Georgia Bold'),('i','Georgia Italic')]:
    fm.registerFont(TTFont(k,str(F/(v+'.ttf'))))
W,H,M=620,832,43
A=W-2*M
navy='#102F43'; ink='#203849'; muted='#4A6271'; teal='#006E67'; sea='#CFECE6'; fog='#F1F5F6'; line='#D0DEE2'; paper='#FFFFFF'; amber='#91470C'; gold='#FFF1DE'; red='#AA3F2F'; blue='#275A88'; pale='#EAF1FA'
sections=['','Executive summary','Significant discoveries','Failed hypotheses','Unexplained phenomena','Remaining research opportunities','Questions for human researchers','Experimental infrastructure','Recommended reading']
def width(s,f='r',size=11):
    return fm.stringWidth(str(s),f,size)
class Page:
 def __init__(self,name,title,total):
    self.c=Canvas(str(OUT/(name+'.pdf')),pagesize=(W,H),invariant=1,pageCompression=1)
    self.c.setTitle(title)
    self.c.setAuthor('RISC-V microarchitecture research group')
    self.c.setSubject('Internal research review | Evidence freeze 887f41b | 20 December 2026')
    self.no=0; self.total=total; self.y=0
 def box(self,x,y,w,h,col,r=0):
    c=self.c
    c.setFillColor(HexColor(col))
    c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
 def rule(self,x,y,x2,y2,col=line,th=0.7):
    c=self.c
    c.setStrokeColor(HexColor(col));c.setLineWidth(th);c.line(x,H-y,x2,H-y2)
 def txt(self,x,y,s,size=11,f='r',col=ink,align='left',limit=None):
    s=str(s)
    w=width(s,f,size)
    if limit is not None and w>limit+.1: raise ValueError((self.no,s,w,limit))
    if align=='right': x-=w
    if align=='center': x-=w/2
    if x<0 or x+w>W+.1:raise ValueError((self.no,x,w,s))
    self.c.setFont(f,size)
    self.c.setFillColor(HexColor(col))
    self.c.drawString(x,H-y-size*.80,s)
    return w
 def link(self,x,y,s,url,size=10,f='b',col=teal,lim=None):
    w=self.txt(x,y,s,size,f,col,limit=lim)
    r=(x,H-y-size-2,x+w,H-y+2)
    self.rule(x,y+size+1,x+w,y+size+1,col,.5)
    if isinstance(url,int): self.c.linkRect('',f'page{url}',r,relative=0,thickness=0)
    else: self.c.linkURL(url,r,relative=0,thickness=0)
    return w
 def para(self,s,size=11.3,gap=10,f='r',col=ink,w=A,x=M,lh=None):
    lh=lh or size*1.36
    for t in simpleSplit(s,f,size,w):
        self.txt(x,self.y,t,size,f,col,limit=w)
        self.y+=lh
    self.y+=gap
 def tag(self,s,col=teal,gap=7):
    self.txt(M,self.y,s.upper(),9.1,'b',col)
    self.y+=10+gap
 def h(self,t):
    self.y+=4
    self.txt(M,self.y,t,15,'sb',navy,limit=A)
    self.y+=24
 def start(self,sec,title,sub,small=25):
    self.no+=1
    c=self.c
    c.bookmarkPage(f'page{self.no}')
    c.addOutlineEntry(f'{self.no:02d}   {title}',f'page{self.no}')
    self.box(0,0,W,5,teal)
    self.txt(M,25,f'{sec:02d}    /    {sections[sec].upper()}',9,'b',teal)
    self.txt(W-M,25,'ARCHITECTURE REVIEW     /     20 DEC 2026',8.6,'b',muted,'right')
    self.rule(M,43,W-M,43)
    self.y=61
    self.txt(M,self.y,title,small,'sb',navy,limit=A)
    self.y+=small+12
    self.para(sub,12.3,16,'s',muted,lh=17.5)
 def finish(self,*ev):
    print(self.no,'bottom',round(self.y))
    assert self.y<=757,(self.no,'page overflow',self.y)
    if ev:
        self.txt(M,762,'EVIDENCE',8.4,'b',muted)
        x=M+55
        for a in ev:
            x+=self.link(x,761,a,'Evidence/index.html#'+a.split()[0],9.2)+16
        if x-16>W-M:raise ValueError(ev)
    self.rule(M,783,W-M,783)
    self.txt(M,796,'RISC-V    /    OUT-OF-ORDER EXECUTION',8.3,'b',muted)
    self.txt(W/2+18,796,'PAUSED     •     887f41b',8.3,'b',teal,'center')
    self.txt(W-M,795,'BRIEF     /     01' if self.total==1 else f'{self.no:02d}     /     {self.total:02d}',9,'b',navy,'right')
    self.c.showPage()
 def save(self):
    assert self.no==self.total,(self.no,self.total)
    self.c.save()
 def call(self,k,t,warn=False,size=11.1):
    col,bg=(amber,gold) if warn else (teal,'#E6F5F1')
    n=len(simpleSplit(t,'r',size,A-32))
    h=34+size*1.34*n+8
    self.box(M,self.y,A,h,bg,5)
    self.box(M,self.y+4,3,h-8,col)
    self.txt(M+15,self.y+11,k.upper(),9.1,'b',col,limit=A-28)
    self.y+=29
    self.para(t,size,13+11,'r',ink,A-32,M+15,size*1.34)
 def table(self,header,rows,ws,right=(),size=10.4,pad=7,head=9.4,high=()):
    assert sum(ws)==A,(sum(ws),A)
    for j,row in enumerate([header]+list(rows)):
        assert len(row)==len(ws)
        sz=size if j else head
        texts=[simpleSplit(str(s),'b' if j==0 or i==0 else 'r',sz,ws[i]-14) for i,s in enumerate(row)]
        lh=sz*1.24
        ht=2*pad+max(map(len,texts))*lh
        self.box(M,self.y,A,ht,navy if not j else '#E2F3EE' if j in high else fog if j%2 else '#FAFCFC')
        x=M
        for i,lines in enumerate(texts):
            align='right' if i in right else 'left'
            for l,t in enumerate(lines):
                self.txt(x+(ws[i]-7 if i in right else 7),self.y+pad+lh*l,t,sz,'b' if j==0 or i==0 else 'r',paper if j==0 else ink,align,ws[i]-14)
            x+=ws[i]
        self.y+=ht
        if j:self.rule(M,self.y,W-M,self.y)
    self.y+=13
 def arrow(self,x,y,x2,c=teal):
    self.rule(x,y,x2,y,c,1.3)
    for dy in [-3,3]:self.rule(x2-4,y+dy,x2,y,c,1.3)
 def flow(self,items,warn=(),gap=18):
    w=(A-(len(items)-1)*gap)/len(items)
    for i,(k,v) in enumerate(items):
        x=M+i*(w+gap)
        self.box(x,self.y,w,53,gold if i in warn else '#E4F2F1',5)
        self.txt(x+w/2,self.y+11,k,10.5,'b',amber if i in warn else teal,'center',w-7)
        self.txt(x+w/2,self.y+30,v,9.5,'r',ink,'center',w-6)
        if i<len(items)-1:self.arrow(x+w+3,self.y+26,x+w+gap-3)
    self.y+=66
 def note(self,s):
    self.para(s,9.7,11,'r',muted)
 def bullets(self,items):
    for label,t in items:
        self.txt(M,self.y,label,10.1,'b',teal,limit=110)
        self.para(t,11.1,11,'r',ink,A-118,M+118)
 def metric(self,items):
    w=(A-16)/3
    for i,(v,k,label) in enumerate(items):
        x=M+i*(w+8)
        self.box(x,self.y,w,88,navy,5)
        self.txt(x+12,self.y+11,v,20,'sb',paper,limit=w-20)
        self.txt(x+12,self.y+43,k,10.8,'b',sea,limit=w-20)
        self.txt(x+12,self.y+63,label,9.5,'r',paper,limit=w-20)
    self.y+=105
