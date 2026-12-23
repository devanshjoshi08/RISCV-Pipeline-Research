from html.parser import HTMLParser
import sys
class Parse(HTMLParser):
 def __init__(self):
  super().__init__();self.depth=0
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  if tag=='div':
   if self.depth:self.depth+=1
   elif 'entry-content' in attrs.get('class','') or 'post-content' in attrs.get('class',''):self.depth=1
  if self.depth and tag=='img':print(attrs.get('alt',''),end='')
  if self.depth and tag=='a':print('<'+attrs.get('href','')+'>',end='')
  if self.depth and tag in ('li','p','br','h2','h3'):print()
 def handle_endtag(self,tag):
  if self.depth and tag=='div':self.depth-=1
 def handle_data(self,d):
  if self.depth:print(d,end='')
Parse().feed(sys.stdin.read())
