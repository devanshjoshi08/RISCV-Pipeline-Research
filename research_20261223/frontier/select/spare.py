"""Stress against filling every already-paid-for row of one or two tiles."""
from pathlib import Path
s='#include <queue>\n'+Path('reject.mm').read_text()
for a,b in [
 ('vector<char> active(c.R,mode<2);','bool prune=mode==2||mode==3||mode==6;vector<char> active(c.R,!prune);'),
 ('if(mode>=2){auto begin=','if(prune){auto begin='),
 ('if(mode==0||mode==2){','''if(mode>=4){
          // Lower cost first. Each retry starts on the newly exposed roots.
          priority_queue<pair<double,int>> todo;
          for(int z:roots)if(z>=0)todo.emplace(0,-z);
          int cap=mode==5?64:32;
          while(!todo.empty()&&n<cap){
             auto [score,neg]=todo.top();todo.pop();
             int z=-neg;add(z);
             int k=0;double fail=1;
             for(int global:c.f.children[c.off+z]){
                 int child=global-c.off;
                 double prob=.9-.65*u(z,k,draw);
                 if(active[child])todo.emplace(mode==7?score+log(prob*fail):score-1.-16.*k,-child);
                 fail*=1.-prob;k++;
             }
          }
       }else if(mode==0||mode==2){'''),
 ('assert(mode==1||mode==3);','assert(mode!=0&&mode!=2);'),
 ('for(int B:{1,4})','for(int B:{4,1})'),
 ('if(!s)for(int v=0;v<4;v++)r.run(v,15);','if(!s)for(int v:{2,4,5,6,7})r.run(v,15);'),
 ('for(int draw=0;draw<draws;draw++)','for(int draw=4;draw<draws+4;draw++)'),
 ('for(int arm=0;arm<4;arm++)','int policy[]={2,4,5,6,7};for(int arm=0;arm<5;arm++)'),
 ('int mode=(arm+draw+s/B)%4;', 'int mode=policy[(arm+draw+s/B)%5];')]:
 assert a in s
 s=s.replace(a,b)
Path('cache/spare.mm').write_text(s)
