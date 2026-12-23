#include "hardware.hh"
#include <sstream>
// Optimistic in-order update of both L1 tags and DTLB. DTLB hit != resident data.
// Persist anchor generation to invalidate a pointer on any intervening replacement.
constexpr u64 Nil=~u64(0);
struct Dir{
    struct Node{u64 key=Nil,last=Nil;int age=-1,slot=-1,epoch=0;};
    vector<Node> slots;
    int sets,ways,clock=0;
    Dir(int n,int w):slots(n),sets(n/w),ways(w){require(n%w==0,"set geometry");}
    int lookup(u64 k){
       int b=(k%sets)*ways;
       for(int i=b;i<b+ways;i++)if(slots[i].key==k)return i;
       return -1;
    }
    int oldest(u64 k){
       int b=(k%sets)*ways,v=b;
       for(int i=b;i<b+ways;i++)if(slots[i].age<slots[v].age)v=i;
       return v;
    }
    bool access(u64 k){
       int v=lookup(k);bool hit=v!=-1;
       if(!hit){v=oldest(k);slots[v].key=k;}
       slots[v].age=++clock;
       return hit;
    }
};
struct Data{
    Dir cache{768,12};
    void access(u64 line){
       int v=cache.lookup(line);
       if(v<0){v=cache.oldest(line);cache.slots[v].key=line;cache.slots[v].epoch++;}
       cache.slots[v].age=++cache.clock;
    }
    bool available(const Dir::Node& t)const{
       return t.slot>=0&&cache.slots.at(t.slot).epoch==t.epoch;
    }
    int anchor(const Dir::Node& x,bool any){
       int v=cache.lookup(x.last);
       if(any&&v<0){
          for(auto i=0;i<int(cache.slots.size());i++)if(cache.slots[i].key>>6==x.key&&(v<0||cache.slots[i].age>cache.slots[v].age))v=i;
       }
       return v;
    }
};
struct Shadow{
   Dir entries;int policy=0;
   N hits=0,same=0,load=0,store=0;
   Shadow(int ways,int type):entries(16*ways,ways),policy(type){}
   void probe(u64 page,u64 target,bool write,bool hot,Data& d){
      int v=entries.lookup(page);
      if(v<0)return;
      auto n=entries.slots[v];
      entries.slots[v]={};
      if(!hot)return;
      if(policy&&!d.available(n))return;
      if(policy)require(d.cache.slots[n.slot].key>>6==page,"stale pointer");
      hits++;same+=policy&&d.cache.slots[n.slot].key==target;
      load+=!write;store+=write;
   }
   void insert(Dir::Node n,int slot,Data&d){
      if(n.key==Nil)return;
      if(policy){
         if(slot<0)return;
         n.slot=slot;n.epoch=d.cache.slots[slot].epoch;
         require(d.cache.slots[slot].key>>6==n.key,"anchor");
      }
      auto& e=entries;
      int v=e.oldest(n.key);
      if(policy){
         int start=(n.key%e.sets)*e.ways;
         for(int j=start;j<start+e.ways;j++)if(!d.available(e.slots[j])){v=j;break;}
      }
      n.age=++e.clock;
      e.slots[v]=n;
   }
};
struct Study{
    Dir primary{96,6};
    Data d;
    vector<Dir> expanded;
    vector<Shadow> designs;
    vector<int> capacities{3,4,5,6,8,9,10,12,13,14,16,19,20,22,24};
    N ops=0,primaryMiss=0,loadMiss=0,L1=0,active=0,last=0,any=0;
    vector<N> base;
    Study(){
       for(auto w:capacities){
           expanded.emplace_back(16*(w+6),w+6);base.push_back(0);
           designs.emplace_back(w,0);
           if(w==4||w==8||w==16||w==24){
              designs.emplace_back(w,1);
              designs.emplace_back(w,2);
           }
       }
    }
    void run(const QSample&q,int skip){
       for(auto&o:q.ops){
          bool hot=o.n>skip;
          for(u64 line=o.ea>>6;line<=(o.ea+o.width-1)>>6;line++){
             u64 page=line>>6;ops+=hot;
             int t=primary.lookup(page);
             for(int k=0;k<int(base.size());k++)base[k]+=!expanded[k].access(page)&&hot;
             if(t<0){
                primaryMiss+=hot;loadMiss+=hot&&!o.write;
                L1+=hot&&d.cache.lookup(line)>=0;
                t=primary.oldest(page);
                auto v=primary.slots[t];
                int slot1=-1,slot2=-1;
                if(v.key!=Nil){
                    slot1=d.anchor(v,false);slot2=slot1>=0?slot1:d.anchor(v,true);
                    active+=hot;last+=hot&&slot1>=0;any+=hot&&slot2>=0;
                }
                for(auto& e:designs){
                   e.probe(page,line,o.write,hot,d);
                   e.insert(v,e.policy==1?slot1:slot2,d);
                }
             }
             primary.slots[t]={page,line,++primary.clock};
             d.access(line);
          }
       }
    }
    void print(const string& name)const{
       for(auto& e:designs){
          auto pos=find(capacities.begin(),capacities.end(),e.entries.ways)-capacities.begin();
          cout<<name<<","<<e.entries.slots.size()<<","<<e.policy<<","<<ops<<","<<primaryMiss<<","<<loadMiss<<","<<L1<<","<<active<<","<<last<<","<<any
              <<","<<e.hits<<","<<e.load<<","<<e.store<<","<<e.same<<","<<base.at(pos)<<endl;
       }
    }
};
int main(int argc,char** argv)try{
    cout<<"trace,entries,mode,ops,primary,loadPrimary,sameLinePossible,evict,lastValid,anyValid,hits,loadHits,storeHits,same,unifiedMiss"<<endl;
    for(int i=4;i<argc;i++){
       string a(argv[i]);auto p=a.find('=');
       QSample q(stoi(argv[3]));q.ingest(a.substr(p+1),stoi(argv[1]));
       Study s;s.run(q,stoi(argv[2]));s.print(a.substr(0,p));
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
