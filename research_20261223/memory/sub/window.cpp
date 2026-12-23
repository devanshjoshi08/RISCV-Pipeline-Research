#include "common.hh"
namespace sub {
struct Group {
    int at,n;
    U address,pc;
    bool miss;
};
void analyze(const vector<Mem>&v,int warm,const string& id,Config cfg){
    Cache<64,8> cache;
    unordered_map<U,vector<Group>> sites;
    int loads=0,eligible=0,stores=0;
    for(int i=0;i<int(v.size());i++){
       auto [load,store]=v[i];
       if(load){
          U line=load>>6;
          bool miss=!cache.access(line);
          sites[line].push_back({i,loads++,load,0,miss});
          eligible+=i>=warm;
       }
       if(store){
          cache.access(store>>6);stores+=i>=warm;
       }
    }
    array<int,5> counts{},excess{},uniqueWord{},uniqueByte{},oneByte{};
    int peak=0,maxany=0,misses=0,total=0;
    for(auto&[line,events]:sites){
       int k=0;
       for(int i=0;i<int(events.size());i++){
          auto&e=events[i];if(e.at<warm)continue;
          if(k<i)k=i;
          while(k<int(events.size())&&events[k].at-e.at<cfg.rob&&events[k].n-e.n<cfg.lq)k++;
          maxany=max(maxany,k-i);
          if(!e.miss)continue;
          int n=k-i;peak=max(peak,n);misses++;total+=n;
          U bytes=0,words=0;
          for(int j=i;j<k;j++){
             int off=events[j].address&63;bytes|=1ULL<<off;words|=1ULL<<(off>>3);
          }
          for(int b=0;b<int(counts.size());b++){
             int limit=2<<b;
             if(n<=limit)continue;
             counts[b]++;excess[b]+=n-limit;
             uniqueWord[b]+=popcount(words)<=limit;
             uniqueByte[b]+=popcount(bytes)<=limit;
             oneByte[b]+=popcount(bytes)==1;
          }
       }
    }
    for(int b=0;b<int(counts.size());b++)
      cout<<id<<","<<cfg.rob<<","<<cfg.lq<<","<<(2<<b)<<","<<eligible<<","<<stores<<","<<misses<<","<<peak<<","<<maxany<<","<<total<<","<<counts[b]<<","<<excess[b]<<","<<uniqueWord[b]<<","<<uniqueByte[b]<<","<<oneByte[b]<<endl;
}
}
int main(int argc,char**argv){
    assert(argc==5);
    int n=atoi(argv[3]),warm=atoi(argv[4]);vector<sub::Mem>v(n);
    sub::each(argv[1],n,[&](int i,sub::Mem mem){v[i]=mem;});
    for(sub::Config cfg: {sub::Config{384,128},sub::Config{512,192},sub::Config{1024,256}})sub::analyze(v,warm,argv[2],cfg);
}
