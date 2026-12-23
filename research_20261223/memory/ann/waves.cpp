#define BOUNDED
#include "lazy.cpp"
#include "capacity.hh"
struct Bursts{
 vector<unsigned> groups;
 vector<unsigned> heads;
 vector<int> stages;
 void begin(){heads.push_back(0);groups.push_back(0);stages.push_back(0);}
 void pre(){++heads.back();++groups.back();}
 void exact(){++groups.back();}
 void next(){groups.push_back(0);++stages.back();}
};
struct Fetch{
 Bursts& b;
 void batch(){b.next();}
 void operator()(Id){b.exact();}
};
static void summary(const char*name,int q,int ef,int k,const vector<unsigned>& v){
 cout<<name<<","<<q<<","<<ef<<","<<k<<","<<accumulate(v.begin(),v.end(),0ULL)<<","<<count_if(v.begin(),v.end(),[](auto x){return bool(x);});
 for(unsigned slots:{2,4,8,12,16,24,32,64,128}){
    U waves=0;for(auto burst:v)waves+=(burst+slots-1)/slots;cout<<","<<waves;
 }
 cout<<"\n";
}
static void run(const Transcript&t,int q,int ef,int k){
 vector<unsigned> full,eager;
 int mid=0;
 Key upper=inf;
 for(auto& r:t.steps){
   full.push_back(2*r.discovered.size());
   eager.push_back(r.discovered.size());
   unsigned next=0;
   for(auto& p:r.discovered)next+=Key{p.bound[k],p.value.second}<=upper;
   eager.push_back(next);
   upper=r.after;
   mid+=r.discovered.size();
 }
 summary("full",q,ef,k,full);summary("start",q,ef,k,eager);
 for(int mode:{1,2})for(int width:{1,4,8,16,32}){
    Bursts b;
    size_t cap=mode==1?0:ef*2;
    auto a=bounded(t,ef,k,width,cap,mode,[&](Id){b.pre();},Fetch{b},[&](Id){b.begin();});
    ensure(a.heads==unsigned(mid),"head count");
    string name=string(mode==1?"group":"lazy")+to_string(width);
    summary(name.c_str(),q,ef,k,b.groups);
 }
}
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);
 cout<<"policy,query,ef,k,lines,groups,w2,w4,w8,w12,w16,w24,w32,w64,w128\n";
 for(int i=5;i<argc;i++){
    int ef=atoi(argv[i]);ensure(ef>=keep,"ef");
    int j=0;
    for(auto& query:ix.queries){
      auto t=model.exact(query,ef);
      run(t,j++,ef,4);
    }
    cout.flush();
 }
}
