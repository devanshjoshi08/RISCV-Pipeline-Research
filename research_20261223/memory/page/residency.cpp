#include "hardware.hh"
struct Cache{
   struct Slot{u64 tag=~0ULL;int last=-1,ready=0;};
   vector<Slot> slots;
   int sets,ways,clock=0;
   Cache(int kb,int w):slots(kb*1024/64),sets(slots.size()/w),ways(w){}
   int find(u64 line,int time,int duration){
      int base=(line%sets)*ways,v=base;
      for(int i=base;i<base+ways;i++){
         if(slots[i].tag==line){slots[i].last=++clock;return slots[i].ready;}
         if(slots[i].last<slots[v].last)v=i;
      }
      if(duration)slots[v]={line,++clock,time+duration};
      return -1;
   }
};
struct TLB{
    Table t;
    int shift=0;
    bool transform=false;
    explicit TLB(int n,int w,int sh=0):t(n,w),shift(sh){}
    bool scan(u64 page,bool insert){return t.hit(shift?page^(page>>shift):page,insert);}
};
struct Watch{
   Counts c;
   TLB direct{96,6},simple{96,6,4},xor2{96,6,12},large{192,12},large2{384,24},fully{96,96};
   TLB history{32,32},victims{4,4};
   Cache l1{48,12},l2{1024,8};
   struct Mark{int start,retire;};
   unordered_map<u64,Mark> live;
   Unit u{4,38};
   void run(const QSample&q,int skip){
      int i=0,last=0;
      for(auto&o:q.ops){
          if((o.ea&4095)+o.width>4096){c["cross"]+=o.n>skip;continue;}
          int now=o.addr;
          if(now!=last){u.complete(now);last=now;}
          auto line=o.ea>>6,page=o.ea>>12;
          auto a=l1.find(line,now,0),b=l2.find(line,now,160);
          if(a<0)l1.find(line,now,b<0?160:max(14,b-now));
          else l1.find(line,now,0);
          auto m=u.get(now,page,o.n,o.write);
          bool first=m.depth&&o.n==m.owner;
          bool plain=!direct.scan(page,true),x1=!simple.scan(page,true),x2=!xor2.scan(page,true);
          bool big=!large.scan(page,true),big2=!large2.scan(page,true),fa=!fully.scan(page,true);
          bool hist=history.scan(page,true);
          auto& w=live[page];bool overlap=w.retire>now&&w.start<=now;
          if(w.retire<=now)w.start=m.release;
          w.retire=max(w.retire,o.retire);
          if(o.n<=skip)continue;
          c["ops"]++;c["loads"]+=!o.write;
          c["direct"]+=plain;c["xor4"]+=x1;c["xor12"]+=x2;c["large"]+=big;c["large2"]+=big2;c["fully"]+=fa;
          c["miss"]+=m.depth!=0;c["primary"]+=first;c["walk"]+=first&&m.depth==2;
          if(!first)continue;
          c["l1data"]+=a>0&&a<=now;c["l1live"]+=a>now;
          c["l2data"]+=b>0&&b<=now;c["l2live"]+=b>now;
          c["load1"]+=!o.write&&a>0&&a<=now;c["load2"]+=!o.write&&b>0&&b<=now;
          c["store"]+=o.write;
          c["rob"]+=overlap;
          c["residue"]+=hist;c["fallen"]+=!plain;
          c["both"]+=plain&&x1;c["both1"]+=plain&&x1&&a>0&&a<=now;
          c["all"]+=plain&&x1&&fa;c["all1"]+=plain&&x1&&fa&&a>0&&a<=now;
          i++;
      }
      (void)i;
   }
};
int main(int argc,char**argv)try{
    bool first=true;
    int end=stoi(argv[1]),warm=stoi(argv[2]),cfg=stoi(argv[3]);
    string fields="ops loads direct xor4 xor12 large large2 fully cross miss primary walk l1data l1live l2data l2live load1 load2 store rob residue fallen both both1 all all1";
    vector<string> keys;
    for(size_t i=0;i<fields.size();){
       auto end=fields.find(' ',i);keys.push_back(fields.substr(i,end-i));
       if(end==string::npos)break;i=end+1;
    }
    for(int a=4;a<argc;a++){
       string id(argv[a]);auto pos=id.find('=');
       QSample q(cfg);q.ingest(id.substr(pos+1),end);
       Watch x;x.run(q,warm);
       if(first){cout<<"trace";for(auto&k:keys)cout<<","<<k;cout<<endl;first=false;}
       cout<<id.substr(0,pos);for(auto&k:keys)cout<<","<<x.c[k];cout<<endl;
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
