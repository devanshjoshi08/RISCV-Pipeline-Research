#include "model.hh"
#include <unordered_map>
#include <queue>
#include <vector>
using N=long long;
using U=u64;
struct Counter{
    struct Key{U line; int expire;int high;};
    unordered_map<U,int> refs;
    int peak=0;
    N sum=0;
    void update(U x,int sign){
        auto&count=refs[x];count+=sign;
        require(count>=0,"underflow");
        if(!count)refs.erase(x);
        peak=max(peak,(int)refs.size());
    }
    int measure(int delta){
       sum+=N(delta)*refs.size();
       return int(refs.size());
    }
};
struct Raw {
    struct Token{
       int end,n,ssn,group;
       U addr;
       int width;
       bool operator<(const Token&o)const{return end>o.end;}
    };
    priority_queue<Token> inflight;
    Counter lines,words,groups,pairs;
    int finish=0,peak=0,now=0;
    N sum=0,over16=0,over32=0,over64=0,w16=0,w32=0,w64=0;
    void begin(int q){
        int dt=max(q-finish,0)-max(now-finish,0);
        require(dt>=0,"reverse");
        if(dt>0){
             peak=max(peak,int(inflight.size()));sum+=N(dt)*inflight.size();
             over16+=dt*(inflight.size()>=16);over32+=dt*(inflight.size()>=32);
             over64+=dt*(inflight.size()>=64);
             lines.measure(dt);groups.measure(dt);pairs.measure(dt);
             int x=words.measure(dt);
             w16+=dt*(x>=16);w32+=dt*(x>=32);w64+=dt*(x>=64);
        }
        now=q;
    }
    void modify(Token x,int sign){
       for(U w=x.addr>>4;w<=(x.addr+x.width-1)>>4;w++){
          words.update(w,sign);
          pairs.update((w<<12)|U(x.group&4095),sign);
       }
       for(U z=x.addr>>6;z<=(x.addr+x.width-1)>>6;z++)lines.update(z,sign);
       groups.update(x.group,sign);
    }
    void flush(int t){
       while(!inflight.empty()&&inflight.top().end<=t){
           auto x=inflight.top();inflight.pop();begin(x.end);modify(x,-1);
       }
       begin(t);
    }
    void add(Token x){inflight.push(x);modify(x,1);}
    int depth()const{return int(inflight.size());}
};
struct Totals{
   N loads=0,writes=0,some=0,one=0,two=0,four=0,many=0,sumBypassed=0,shortBypass=0,tail=0,peakStart=0,viol=0,hit=0;
   N shadow=0,reduced=0,track=0,masked=0,risk=0,excess16=0,excess32=0,excess64=0,late=0;
   Raw ordinary,covered;
   static U overlap(const Op& l,const Op&s){
       U top=min(l.ea+l.width,s.ea+s.width),bot=max(l.ea,s.ea);
       if(bot>=top)return 0;
       U n=top-bot;
       return (n==64?~U(0):((U(1)<<n)-1))<<(bot-l.ea);
   }
   void simulate(QSample&q,int n,int warm){
       ByStore by(q,n);int end=0,skip=0;
       for(auto&o:q.ops){
          end=max(end,o.retire);
          if(o.n<=warm)skip=max(skip,o.retire);
       }
       ordinary.finish=covered.finish=skip;
       tail=end-skip;
       for(auto&o:q.ops){
           bool counted=o.n>warm;
           if(o.write){writes+=counted;continue;}
           loads+=counted;
           int t=o.addr;
           int unresolved=0,youngest=0,youngUsed=0,used=0;
           int stop=0,stopUsed=0;
           U needed=o.width==64?~U(0):((U(1)<<o.width)-1);
           bool conflict=false,real=false;
           auto ssn=int(by.ord[o.n])-1;
           for(int j=ssn;j>max(0,ssn-QSample::SQ);j--){
              auto&p=*by.stores.at(j);
              if(p.retire<=t)break;
              auto intersect=overlap(o,p);
              if(p.addr>t){
                 unresolved++;if(!youngest)youngest=j;
                 stop=max(stop,p.addr);
                 if(needed){used++;if(!youngUsed)youngUsed=j;stopUsed=max(stopUsed,p.addr);}
                 conflict|=intersect!=0;
                 real|=bool(needed&intersect);
              }else needed&=~intersect;
           }
           if(!unresolved)continue;
           ordinary.flush(t);covered.flush(t);
           if(counted){
               some++;one+=unresolved==1;two+=unresolved<=2;four+=unresolved<=4;
               many+=unresolved>16;sumBypassed+=unresolved;shortBypass+=stop-t<=2;
               viol+=real;hit+=conflict;shadow+=conflict&&!real;
               reduced+=used<unresolved;track+=used>0;masked+=used==0;
               risk+=stop-t;late+=stop>o.data;
               excess16+=ordinary.depth()>=16;excess32+=ordinary.depth()>=32;excess64+=ordinary.depth()>=64;
           }
           ordinary.add({stop,o.n,ssn,youngest,o.ea,o.width});
           if(used)covered.add({stopUsed,o.n,ssn,youngUsed,o.ea,o.width});
       }
       ordinary.flush(end);covered.flush(end);
       require(!ordinary.depth()&&!covered.depth(),"leak");
    }
    void print(string name){
        cout<<name;
        for(N x:{loads,writes,some,one,two,four,many,sumBypassed,shortBypass,tail,viol,hit,shadow,reduced,track,masked,risk,excess16,excess32,excess64,late})cout<<","<<x;
        for(auto*r:{&ordinary,&covered})cout<<","<<r->sum<<","<<r->peak<<","<<r->lines.sum<<","<<r->words.sum<<","<<r->groups.sum<<","<<r->pairs.sum<<","<<r->over16<<","<<r->over32<<","<<r->over64<<","<<r->w16<<","<<r->w32<<","<<r->w64;
        cout<<endl;
    }
};
int main(int argc,char**argv)try{
   cout<<"trace,loads,writes,some,one,two,four,many,relations,short,cycles,viol,hit,shadow,reduced,track,masked,risk,excess16,excess32,excess64,late";
   for(string p:{"raw","mask"})for(string v:{"Count","Peak","Lines","Words","Groups","Pairs","Over16","Over32","Over64","W16","W32","W64"})cout<<","<<p<<v;
   cout<<endl;
   int n=stoi(argv[1]),warm=stoi(argv[2]),cfg=stoi(argv[3]);
   for(int i=4;i<argc;i++){
      string name(argv[i]);auto pos=name.find('=');
      QSample q(cfg);ingest(q,name.substr(pos+1),n);
      Totals x;x.simulate(q,n,warm);x.print(name.substr(0,pos));
   }
   return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
