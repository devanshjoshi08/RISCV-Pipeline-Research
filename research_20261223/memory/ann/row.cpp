#define ROW_BARRIER
#include "barrier.cpp"
#include <tuple>
struct Due{
 int n;
 vector<vector<vector<int>>> release;
 vector<vector<int>> count,rowcap;
 int total=0;
 Due(int m):n(m),release(n),count(n,vector<int>(n+1)),rowcap(n,vector<int>(n+1)){}
 template<class FN>
 void build(const Transcript&t,FN path){
    vector<vector<int>> jobs(n,vector<int>(n+1));
    for(int j=0;j<n;j++)for(auto&p:t.steps[j].discovered){
       vector<int> due;
       for(int k=0;k<steps;k++){
         Key low{k?path(p,k-1):0u,p.value.second};
         int b=j+1;
         while(b<=n&&low>(b<n?t.steps[b].current:t.stop))b++;
         if(b>n)break;
         due.push_back(b);jobs[j][b]++;total++;
         rowcap[j][b]=max(rowcap[j][b],int(due.size()));
       }
       if(!due.empty())release[j].push_back(due);
    }
    for(int b=1;b<=n;b++)for(int a=b-1;a>=0;a--){
       count[a][b]=jobs[a][b]+count[a][b-1];
       rowcap[a][b]=max(rowcap[a][b],rowcap[a][b-1]);
       if(a+1<b){
         count[a][b]+=count[a+1][b]-count[a+1][b-1];
         rowcap[a][b]=max(rowcap[a][b],rowcap[a+1][b]);
       }
    }
    ensure(count[0][n]==total,"containment");
 }
 // Each item represents one ready row head. Use future deadlines only to choose order.
 int edf(int slots,int mode=0){
   using Item=tuple<int,int,int,int>;
   using Ready=priority_queue<Item,vector<Item>,greater<Item>>;
   struct Head{const vector<int>* due;int done;};
   vector<Head> heads;
   Ready ready;
   auto offer=[&](int id){
      auto &h=heads[id];auto &due=*h.due;
      if(h.done==int(due.size()))return;
      int d=due[h.done],same=1;
      while(h.done+same<int(due.size())&&due[h.done+same]==d)same++;
      int remain=int(due.size())-h.done;
      ready.emplace(d,mode==1?-same:0,mode?-remain:0,id);
   };
   int waves=0,served=0;
   vector<int> chosen;
   for(int j=0;j<n;j++){
      for(auto& ds:release[j]){heads.push_back({&ds,0});offer(int(heads.size())-1);}
      while(!ready.empty()&&get<0>(ready.top())==j+1){
         chosen.clear();
         while(!ready.empty()&&int(chosen.size())<slots){
            int id=get<3>(ready.top());ready.pop();chosen.push_back(id);
         }
         waves++;
         for(int id:chosen){served++;heads[id].done++;offer(id);}
      }
      ensure(ready.empty()||get<0>(ready.top())>j+1,"missed duty");
   }
   ensure(ready.empty()&&served==total,"completion");
   return waves;
 }
 void solve(int slots,int q,int ef){
    vector<int> flat(n+1),row(n+1);
    for(int b=1;b<=n;b++)for(int a=0;a<b;a++){
       int vol=(count[a][b]+slots-1)/slots;
       flat[b]=max(flat[b],flat[a]+vol);
       row[b]=max(row[b],row[a]+max(vol,rowcap[a][b]));
    }
    int naive=edf(slots),longrow=edf(slots,1);
    ensure(row[n]>=flat[n]&&min(naive,longrow)>=row[n],"window");
    cout<<dim<<","<<q<<","<<ef<<","<<slots<<","<<n<<","<<total<<","<<flat[n]<<","<<row[n]<<","<<naive<<","<<longrow<<"\n";
 }
};
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
#ifdef FASHION
 PackedDB db(ix,true);
#endif
 Solver model(ix);
 cout<<"dim,query,ef,slots,pops,mandatory,ideal,row,naive,longrow\n";
 for(int a=5;a<argc;a++){
    int ef=atoi(argv[a]);int n=0;
    for(auto&q:ix.queries){
       auto t=model.exact(q,ef);
       Due summary(t.steps.size());
#ifdef FASHION
       auto v=paths(q,db,t,0);
       summary.build(t,[&](const Point&p,int k){return v[p.value.second][k];});
#else
       summary.build(t,[&](const Point&p,int k){return k?p.value.first:p.bound[4];});
#endif
       for(int slots:{2,4,8,12,16,24,32,64})summary.solve(slots,n,ef);
       n++;
    }
    cout.flush();
 }
}
