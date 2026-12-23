"""Build a shared verification include without modifying either archived pilot source."""
from pathlib import Path
cache=Path('cache')
trees=Path('tree.cc').read_text().split(' void partial()')[0]+ '};\n'
trees=trees.replace('struct Tree {','''struct Resident : Model {
 map<string,F> params;
 const F &read(const string& key,int n){
   auto p=params.find(key);
   if(p==params.end())p=params.emplace(key,Model::read(key,n)).first;
   assert(p->second.size()==n);return p->second;
 }
};
struct Tree {''').replace(' Model m;', ' Resident m;').replace(
 'F w=m.read("model.embed_tokens",V*D),final=', 'const F& w; Tree(const F& w):w(w){} F final=')
s=Path('paths.cc').read_text().split('int main(')[0]
for old,new in [
 ('struct Bench{','struct Bench{\n Input prompts;vector<vector<int>>context;'),
 (' Bench(){',''' Bench(){
    context.resize(prompts.names.size());for(int i=0;i<prompts.n;i++)context[prompts.seq[i]].push_back(prompts.ids[i]);'''),
 ('mode==2||mode==4','mode==2||mode==4||mode==5'),
 ('int cols=f.n-1+extra;','''int cols=f.n-1+extra+(mode==5?f.len[v]:0);
          auto token=[&](int j){int a=j-(f.n-1);return a<0?f.id[v*f.n+j+1]:mode==5?context[f.series[v]][a]:a;};'''),
 ('j<f.n-1?f.id[v*f.n+j+1]:j-(f.n-1)','token(j)'),
 ('k<f.n-1?f.id[v*f.n+k+1]:k-(f.n-1)','token(k)')]:
 assert old in s
 s=s.replace(old,new)
for d in [cache,cache/'qbuild']:
 (d/'body.hh').write_text(s+trees)
