#include "trace.hh"
enum Mode {LRU,Freq,Recent,Landmark,Offline,M};
const char* label[M]={"lru","lfu","decay","mixed","oracle"};
struct Counts {long rows,m[9]; void hit(int missed){rows++;m[missed]++;}};
constexpr int bins=32;
int main(int argc,char** argv){
  Data d(argv[1]);int E=d.E,L=d.L,step=E/bins;
  map<string,vector<Counts>> out;
  // Stratify by task, alternating prompts.
  map<string,int> ncase;
  for(auto& p:d.cases){
    int fold=ncase[p.task]++&1;auto& a=out[p.task+','+to_string(fold)];a.resize(M*L*(bins+1));
    int warm=min(32,p.n/4);
    for(int l=0;l<L;l++){
      vector<Path> rows;
      for(int t=0;t<p.n;t++)rows.push_back(p.rows[t*L+l]);
      int nxt[256],freq[256]={},last[256]={},seen[256]={};double recent[256]={};
      vector<array<int,8>> next(p.n);
      fill_n(nxt,E,p.n+1);
      for(int t=p.n-1;t>=0;t--)for(int k=0;k<8;k++){
         int id=rows[t][k];
         next[t][k]=nxt[id];nxt[id]=t;
      }
      vector<int> live;
      double add=1;
      // Offline maximum hits with expert weights on CPU and zero-cost refresh.
      // Maintain latest live reuse interval for each future hit when bypass allowed.
      vector<set<pair<int,int>>> allowed(bins+1);
      for(int t=0;t<p.n;t++){
         auto& r=rows[t];
         for(int m=0;m<Offline;m++) {
           auto score=[&](int i){
             switch(m){
              case LRU:return double(last[i]);
              case Freq:return double(freq[i]*3000+last[i]);
              case Recent:return recent[i];
              default:return recent[i]+add*.12*(t-last[i]==0);
             }
           };
           int need[8];
           if(t>=warm){
             // Rank just the demanded experts.
             for(int k=0;k<8;k++){
                int id=r[k];if(!seen[id]){need[k]=E+1;continue;}
                double x=score(id);int n=1;
                for(int other:live){double y=score(other);n+=(y>x||(y==x&&other<id));}
                need[k]=n;
             }
             for(int b=0;b<=bins;b++) {
               int failed=0;for(auto j:need)failed+=j>b*step;
               a[(m*L+l)*(bins+1)+b].hit(failed);
             }
           }
         }
         for(int b=0;b<=bins;b++){
           auto& q=allowed[b];
           int hit=0;while(q.size()&&q.begin()->first==t){hit++;q.erase(q.begin());}
           if(t>=warm)a[(Offline*L+l)*(bins+1)+b].hit(8-hit);
           for(int k=0;k<8;k++){
             if(next[t][k]>=p.n||next[t][k]<warm)continue;
             q.emplace(next[t][k],r[k]);
             if(q.size()>b*step)q.erase(prev(q.end()));
           }
         }
         for(auto id:r){freq[id]++;recent[id]+=add;last[id]=t+1;if(!seen[id])live.push_back(id);seen[id]=1;}
         add*=exp2(1./8);
      }
    }
  }
  cout<<"task,fold,mode,layer,capacity,layers,m0,m1,m2,m3,m4,m5,m6,m7,m8\n";
  for(auto& [k,v]:out)for(int m=0;m<M;m++)for(int l=0;l<L;l++)for(int b=0;b<=bins;b++){
     auto& a=v[(m*L+l)*(bins+1)+b];
     cout<<k<<','<<label[m]<<','<<l<<','<<b*step<<','<<a.rows;
     for(long i:a.m)cout<<','<<i;cout<<'\n';
  }
}
