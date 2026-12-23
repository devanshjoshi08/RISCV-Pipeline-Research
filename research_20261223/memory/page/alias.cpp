#include "hardware.hh"
struct Pending{int lo,hi,n,time;u64 page;};
struct Sample {
   int skip,window;
   vector<Pending> unresolved;
   Counts c;
   void probe(const QSample& q,int walkers,int delay){
      Unit u(walkers,delay);
      int stamp=0;
      for(auto&o:q.ops){
          int t=o.addr;
          if(t!=stamp){
             stamp=t;u.complete(t);
             erase_if(unresolved,[&](const Pending& p){return p.time<=t;});
          }
          int ready=t+1,conflict[3]{},wait=0,hit=0,chain=0;
          bool l1miss=false,walking=false,joined=false,storeOwner=false,oldest=false;
          int probes=0;
          for(u64 a=o.ea;a<o.ea+o.width;){
             auto page=a>>12,lim=min(u64(o.ea+o.width),u64((page+1)<<12));
             int lo=a&4095,hi=int(lim-a)+lo;
             auto m=u.get(t,page,o.n,o.write);ready=max(ready,m.release);
             l1miss|=m.depth!=0;walking|=m.depth==2;
             if(o.n!=m.owner){
                joined=true;storeOwner|=m.store;oldest|=o.n<m.owner;
                chain=max(chain,t-m.t);
             }
             if(m.depth==2)wait=max(wait,m.release-m.t-10-delay);
             if(o.write){
                if(m.release>t+1)unresolved.push_back({lo,hi,o.n,m.release,page});
             }else for(auto&p:unresolved){
                if(p.n>=o.n||p.n+window<o.n)continue;
                hit=max(hit,p.time);
                if(p.page==page)continue;
                if(p.lo<hi&&lo<p.hi)conflict[0]=max(conflict[0],p.time);
                if(p.lo/16<=(hi-1)/16&&lo/16<=(p.hi-1)/16)conflict[1]=max(conflict[1],p.time);
                if(p.lo/64<=(hi-1)/64&&lo/64<=(p.hi-1)/64)conflict[2]=max(conflict[2],p.time);
             }
             a=lim;probes++;
          }
          if(o.n<=skip)continue;
          c["pages"]+=probes;c["operations"]++;
          c["lookups"]+=l1miss&&!joined;c["pwalks"]+=walking&&!joined;c["waits"]+=wait&&!joined;
          if(o.write){c["stores"]++;c["smiss"]+=l1miss;c["swalk"]+=walking;continue;}
          c["loads"]++;c["lmiss"]+=l1miss;c["lwalk"]+=walking;
          c["ljoin"]+=joined;c["ljoinStore"]+=storeOwner;c["olderJoin"]+=oldest;
          c["lwalkQ"]+=wait>0;c["residualQ"]+=max(0,wait-chain);
          c["dataBlocked"]+=max(0,ready-o.data);c["afterTranslation"]+=max(0,ready-t-1);
          c["priorTrans"]+=hit>t+1;c["priorLate"]+=hit>ready;
          for(int k=0;k<3;k++){
             string level=to_string(k==0?1:k==1?16:64);
             int pending=conflict[k];
             c["on"+level]+=pending>t+1;
             c["late"+level]+=pending>ready;
             c["delay"+level]+=max(0,pending-ready);
             c["extra"+level]+=max(0,pending-max(ready,o.data));
          }
      }
   }
};
int main(int argc,char**argv)try{
    bool first=true;
    int end=stoi(argv[1]),warm=stoi(argv[2]),cfg=stoi(argv[3]);
    for(int a=4;a<argc;a++){
       string id(argv[a]);auto pos=id.find('=');
       QSample q(cfg);q.ingest(id.substr(pos+1),end);
       for(auto [walks,delay]:{pair{0,38},pair{4,38},pair{2,100}}){
          Sample x{warm,QSample::W,{},{}};
          x.probe(q,walks,delay);
          if(first){
             cout<<"trace,walkSlots,walkAdd";
             for(auto&[k,v]:x.c)cout<<","<<k;
             cout<<endl;
             first=false;
          }
          cout<<id.substr(0,pos)<<","<<walks<<","<<delay;
          for(auto&[k,v]:x.c)cout<<","<<v;
          cout<<endl;
       }
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
