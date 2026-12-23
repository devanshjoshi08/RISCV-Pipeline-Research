#define AMBIGUITY_HELPERS_ONLY
#include "ambiguity.cc"
struct Breakdown{
    long n=0,nRMW=0,nStack=0,nVec=0,nUnknown=0,nForced=0,nReady=0,nEarly=0,nLast=0,nStrict=0,nPure=0,nNoRMW=0;
    long n2=0,n4=0,n8=0,n16=0,nBig=0,nShort=0,nZero=0,nTrap=0,nWrite=0,nRepeat=0;
    long tAll=0,tNoRmw=0,tReady=0,tEarly=0,tLast=0;
};
int main(int argc,char**argv){
    assert(argc==3);int n=1800000,warm=600000;
    Graph g(n,384,6,10,2);g.read(argv[1],true,false);
    Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);
    Breakdown stats[4]{};
    vector<unsigned> acts(n+1);
    v2::Stream input(argv[1]);deque<St> live;vector<const St*> late;
    unordered_map<U,U> previous;
    vector<U> prior(n+1,~U(0));
    deque<int> committed;
    for(int i=1;i<=n;i++){
        const auto&v=input.next();auto&m=raw.m[i];auto&r=g.recs[i];int ren=g.times[i].ren;
        while(!committed.empty()&&g.times[committed.front()].ret<ren){
            int j=committed.front();previous[g.recs[j].pc]=raw.m[j].store_addr;committed.pop_front();
        }
        while(!live.empty()&&g.times[live.front().id].ret<ren)live.pop_front();
        if(i>warm&&m.read){
            int width=m.read,issue=ren+2;
            for(int j=0;j<r.parents;j++)issue=max(issue,g.times[r.producer[j]].done);
            U a=m.address;
            auto addr=[&](int id){return h.slots[id].address[Common];};
            bool hazard=false;
            for(int j=m.begin;j<m.limit;j++)if(addr(raw.producers[j])>issue)hazard=true;
            acts[i]|=1u<<28;
            if(hazard){
                acts[i]|=1u<<29;
                late.clear();const St*base=nullptr;
                for(auto it=live.rbegin();it!=live.rend();++it){
                    auto&s=*it;
                    if(addr(s.id)>issue){late.push_back(&s);continue;}
                    if(s.a+U(s.len)<=a||s.a>=a+U(width))continue;
                    if(s.a<=a&&s.a+U(s.len)>=a+U(width))base=&s;
                    break;
                }
                if(base&&h.slots[base->id].address[All]<=issue){
                    auto value=base->bytes.data()+(a-base->a);
                    for(int c=0;c<4;c++){
                        int count=0,peak=0;
                        bool ok=true,strict=true,zero=true,rmw=false,stack=false,vec=false,unknown=false,forced=false,ready=true,early=true,last=true,repeated=true;
                        for(int j=0;j<width;j++)zero&=!value[j];
                        for(auto s:late){
                            bool possible=false;
                            if(!equal(*s,value,width,a,bits[c],possible)){ok=false;break;}
                            int j=s->id;
                            repeated&=((prior[j]^s->a)&((1<<bits[c])-1))==0&&prior[j]!=~U(0);
                            if(!possible)continue;
                            count++;peak=max(peak,addr(j)-issue);
                            if(s->a!=a||s->len!=width||memcmp(s->bytes.data(),value,width))strict=false;
                            auto& z=h.slots[j];
                            auto& p=h.patterns.table.at(g.recs[j].pc);
                            rmw|=z.rmw;stack|=z.stack||z.stackAny;vec|=z.vector;
                            if(p.stable&&p.simple&&!p.bad()){
                                bool any=(p.legal>>p.count)&1;
                                for(int k=0;k<p.count;k++)if(p.legal&(1<<k)){
                                    any|=z.ready[k]<=issue;ready&=z.ready[k]<=issue;
                                }
                                forced|=z.forced;early&=any;
                                last&=(z.ready[p.count-1]<=issue&&(p.legal&(1<<(p.count-1))))||((p.legal>>p.count)&1);
                            }else{
                                unknown=true;ready=early=last=false;
                            }
                        }
                        if(!ok)continue;
                        assert(count);
                        assert(!memcmp(value,v.bytes+128,width));
                        auto&t=stats[c];t.n++;t.nRMW+=rmw;t.nStack+=stack;t.nVec+=vec;t.nUnknown+=unknown;
                        t.nForced+=forced;t.nReady+=ready;t.nEarly+=early;t.nLast+=last;t.nStrict+=strict;
                        t.nPure+=!m.write;t.nNoRMW+=!rmw;t.n2+=width==2;t.n4+=width==4;
                        t.n8+=width==8;t.n16+=width==16;t.nBig+=width>16;t.nShort+=peak<=3;t.nZero+=zero;t.nWrite+=m.write!=0;
                        t.nRepeat+=repeated;
                        unsigned mask=1 | int(!rmw)<<1 | int(ready)<<2 | int(early)<<3 | int(last)<<4;
                        acts[i]|=mask<<(c*5);
                    }
                }
            }
        }
        if(m.write){
            live.push_back({i,int(m.write),m.store_addr,{}});
            memcpy(live.back().bytes.data(),v.bytes+128+4*64,m.write);
            if(live.size()>114)live.pop_front();
            if(previous.count(r.pc))prior[i]=previous.at(r.pc);
            committed.push_back(i);
        }
    }
    vector<Time> times(n+1);
    vector<int> loadIds;
    for(int i=1;i<=n;i++)if(raw.m[i].read){loadIds.push_back(i);g.recs[i].store=0;}
    auto replay=[&](int index){
        unsigned chosen=1u<<index;
        for(int i=1;i<=n;i++){
            auto&m=raw.m[i];
            auto t=g.step(i,times);
            if(m.read&&!(acts[i]&chosen)){
                for(int q=m.begin;q<m.limit;q++)t.done=max(t.done,times[raw.producers[q]].done+1);
                t.ret=max(t.ret,t.done);
            }
            times[i]=t;
        }
        return times[n].ret-times[warm].ret;
    };
    long orig=replay(30),all=replay(28),rawall=replay(29);
    for(int c=0;c<4;c++){
        auto&t=stats[c];long a=orig,b=orig,d=orig,e=orig,f=orig;
        if(t.n)a=replay(c*5);
        if(t.nNoRMW)b=t.nNoRMW==t.n?a:replay(c*5+1);
        if(t.nReady)d=replay(c*5+2);
        if(t.nEarly)e=t.nEarly==t.nReady?d:replay(c*5+3);
        if(t.nLast)f=t.nLast==t.nEarly?e:replay(c*5+4);
        assert(all<=rawall&&rawall<=a&&a<=b&&b<=d&&d<=orig);
        cout<<argv[2]<<','<<bits[c];
        for(long v:{t.n,t.nRMW,t.nStack,t.nVec,t.nUnknown,t.nForced,t.nReady,t.nEarly,t.nLast,t.nStrict,t.nPure,t.nNoRMW,t.n2,t.n4,t.n8,t.n16,t.nBig,t.nShort,t.nZero,t.nWrite,t.nRepeat,orig,orig-all,orig-rawall,orig-a,orig-b,orig-d,orig-e,orig-f})cout<<','<<v;
        cout<<'\n';
    }
}
