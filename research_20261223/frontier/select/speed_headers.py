"""Generate variants from frozen verifier. Keep the original timings intact."""
from pathlib import Path
import body_headers
p=Path('cache/body.hh').read_text()
for a,b in [
 ('mode==4||mode==5','mode==4||mode>=5'),
 ('(mode==5?f.len[v]:0)','(mode>=5?f.len[v]:0)'),
 ('mode==5?context','mode>=5?context'),
 ('if(mode!=1){','if(mode!=1&&mode!=7){'),
 ('if(f.children[z].empty())continue;', 'if(!active[z-off]||f.children[z].empty())continue;'),
 ('if(mode==1){','''if(mode==7){
                  for(int k=0;k<cols;k++){
                     int id=token(k);
                     float score=cblas_sdot(D,f.h.data()+z*D,1,w.data()+id*D,1)+(g0?g0[id]:0.f);
                     if(k<f.n-1)scores[k+1]=score;
                     best=max(best,score);r.probes++;
                  }
             }else if(mode==1){'''),
 ('vector<Top> all(full);','''if(mode==6){
       // Same branch budget for all requests. Exceeding it triggers full projection.
       int limit=*max_element(f.depth.begin()+off,f.depth.begin()+off+full)+1;
       for(int v=0;v<B;v++){
          int count=0;
          for(int i=0;i<f.n;i++)count+=active[v*f.n+i];
          if(count>limit){fill(active.begin(),active.end(),true);break;}
          for(int i=0;i<f.n&&count<limit;i++)if(!active[v*f.n+i]){active[v*f.n+i]=true;count++;}
       }
    }
    vector<Top> all(full);'''),
 ('((z/f.n)*8+f.depth[z])*V','((f.series[z/f.n]*2+(f.len[z/f.n]==24))*8+f.depth[z])*V')]:
 assert a in p
 p=p.replace(a,b)
p+='\n'+Path('body.cc').read_text().split('#include "body.hh"')[1].split('int main(')[0]
for d in [Path('cache'),Path('cache/qbuild')]:
 (d/'speed.hh').write_text(p)
