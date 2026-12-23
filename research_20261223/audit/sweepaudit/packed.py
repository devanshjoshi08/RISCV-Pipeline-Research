"""Re-evaluate entire speculative windows through the independent archived dense decoder.
The artifact is a log of checks only. No token rows are persisted."""
from pathlib import Path
import tempfile, subprocess, os, hashlib, csv, io
S=Path('../../sweeps').resolve()
for name in ['model.hh','policy.hh','run.cc','../cohort/product.hh']:
 print(name,hashlib.sha256((S/name).read_bytes()).hexdigest(),flush=True)
s=(S/'run.cc').read_text()
def patch(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
patch('int main(int argc,char**argv){',r'''
struct Witness {vector<Tokens> tokens;int base,n,tick; Vec logits;};
vector<Witness> tests;
int main(int argc,char**argv){
''')
patch('auto next=net.execute(in,width,base);',r'''
        // Poison all uncommitted history. Every causal output must ignore this.
        for(auto&layer:net.layers)for(int j=0;j<batch;j++)for(int a=base[j];a<limit;a++){
            fill_n(layer.k.data()+(a*batch+j)*D,D,NAN);
            fill_n(layer.v.data()+(a*batch+j)*D,D,NAN);
        }
        auto next=net.execute(in,width,base);
        if(tick==0||tick==1||tick==9||tick==17){
          for(int j=0;j<batch;j++){
            auto&s=lanes[j];int n=min(width,end-s.at);if(n<1)continue;
            Witness w;
            w.tokens=s.actual;w.base=s.at;w.n=n;w.tick=tick;
            for(int a=0;a<n;a++){
              if(a)w.tokens.push_back(s.slot(s.at+a-1).x);
              auto logits=next.data()+(a*batch+j)*H*V;
              w.logits.insert(w.logits.end(),logits,logits+H*V);
            }
            tests.push_back(move(w));
          }
        }
''')
patch('    cout<<"count,width,horizon',r'''
    // Replay all columns, even uncommitted ones, in an unrolled decode.
    for(int tick:{0,1,9,17}){
        vector<Witness*> group;int steps=0;
        for(auto&w:tests)if(w.tick==tick){group.push_back(&w);steps=max(steps,w.base+w.n);}
        int q=group.size();if(!q)continue;
        Vec x;
        for(int t=0;t<steps;t++){
            vector<int> old;
            for(auto w:group){
                auto prev=t>0&&t<=w->tokens.size()?w->tokens[t-1]:pad;
                old.insert(old.end(),prev.begin(),prev.end());
            }
            Vec block=net.ends.input(old,t);
            x.insert(x.end(),block.begin(),block.end());
        }
        for(auto&l:net.layers){l.k.clear();l.v.clear();l.run(x,q);}
        Vec dense=net.ends.scores(x);
        uint64_t diff=0,count=0;
        for(int i=0;i<q;i++){
            Witness&w=*group[i];
            for(int j=0;j<w.n;j++){
                auto row=dense.data()+((w.base+j)*q+i)*H*V;
                for(int f=0;f<H*V;f++){diff+=row[f]!=w.logits[j*H*V+f];count++;}
            }
        }
        cerr<<"tick "<<tick<<" columns "<<count/(H*V)<<" logits "<<count<<" unequal "<<diff<<endl;
        assert(diff==0);
    }
    cout<<"count,width,horizon''')
with tempfile.TemporaryDirectory(dir='.') as td:
 exe=(Path(td)/'packed').resolve()
 subprocess.run(['c++','-std=c++20','-O3','-ffp-contract=off','-I'+str(S),'-framework','Accelerate','-x','c++','-','-o',str(exe)],input=s,text=True,check=True)
 raw=subprocess.check_output([exe,'4','4','32','0','9131','9','6','5','7','1'],cwd=S/'../frontier/music',env=dict(os.environ,VECLIB_MAXIMUM_THREADS='1'),text=True)
 tab={(r['lane'],r['policy']):r for r in csv.DictReader(open(S/'pilot.csv'))}
 results=list(csv.DictReader(io.StringIO(raw)))
 assert len(results)==20
 for d in results:
  ref=tab[d['lane'],d['policy']]
  for k in d.keys()-{'count'}:assert d[k]==ref[k],(d['policy'],k)
 print('matched all metrics and token digest:',len(results),'trajectories in distinct policy order and batch size')
