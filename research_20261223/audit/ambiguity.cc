#include "../memory/mdpcover.hh"
struct St{
    int id,len;
    U a;
    array<unsigned char,64> bytes{};
};
struct EventStats{
    long long loads=0,late=0,raw=0,path=0,known=0,unknown=0,knownRaw=0,knownPath=0,mismatch=0;
    long long eligible=0,unchanged=0,agree=0,win=0,rawWin=0,pathWin=0,verified=0,lag=0,bad=0;
    long long pure=0,nonzero=0,far=0,strictWin=0;
};
static int bits[]={0,3,6,12};
static int kinds[]={All,Certified,Common};
bool equal(const St&s,const unsigned char*value,int width,U load,int k,bool&potential){
    int step=1<<k;
    int m=1-s.len;
    int offset=m+int((s.a-load-U(m))&U(step-1));
    if(offset>=width)return true;
    potential=true;
    for(;offset<width;offset+=step){
        int low=max(offset,0),high=min(offset+s.len,width);
        if(memcmp(value+low,s.bytes.data()+low-offset,high-low))return false;
    }
    return true;
}
#ifndef AMBIGUITY_HELPERS_ONLY
int main(int argc,char**argv){
    assert(argc==3);int n=1800000,warm=600000;
    Graph g(n,384,6,10,2);g.read(argv[1],true,false);
    Replay raw(g,warm);raw.ingest(argv[1]);Hazard h(g,raw,argv[1]);Predict pred(g,raw,h);
    vector<int> path(n+1);
    for(auto&v:pred.rows)path[v.i]=v.choice[Path];
    EventStats stats[3][4]{};
    v2::Stream input(argv[1]);deque<St> live;vector<const St*> late;
    for(int i=1;i<=n;i++){
        const auto&v=input.next();auto&m=raw.m[i];auto&r=g.recs[i];int ren=g.times[i].ren;
        assert(!v.address(1)&&!v.address(5));
        while(!live.empty()&&g.times[live.front().id].ret<ren)live.pop_front();
        if(i>warm&&m.read){
            int width=m.read,issue=ren+2;
            for(int j=0;j<r.parents;j++)issue=max(issue,g.times[r.producer[j]].done);
            U a=m.address;
            for(int index=0;index<3;index++){
                int role=kinds[index];
                auto addr=[&](int id){return h.slots[id].address[role];};
                bool hazard=false;
                for(int j=m.begin;j<m.limit;j++)if(addr(raw.producers[j])>issue)hazard=true;
                bool waiting=path[i]&&addr(path[i])>issue;
                late.clear();const St*base=nullptr;
                for(auto it=live.rbegin();it!=live.rend();++it){
                    auto&s=*it;
                    if(addr(s.id)>issue){late.push_back(&s);continue;}
                    if(s.a+U(s.len)<=a||s.a>=a+U(width))continue;
                    if(s.a<=a&&s.a+U(s.len)>=a+U(width))base=&s;
                    break;
                }
                for(int c=0;c<4;c++){
                    auto&t=stats[index][c];t.loads++;t.raw+=hazard;t.path+=waiting;t.late+=!late.empty();
                    if(!base||h.slots[base->id].address[All]>issue)continue;
                    t.known++;
                    if(late.empty())continue;
                    t.unknown++;t.knownRaw+=hazard;t.knownPath+=waiting;
                    auto value=base->bytes.data()+(a-base->a);
                    bool correct=!memcmp(value,v.bytes+128,width);t.mismatch+=!correct;
                    int count=0,peak=0;
                    bool ok=true,selected=false,nonzero=false,strict=true;
                    for(int j=0;j<width;j++)nonzero|=bool(value[j]);
                    for(auto s:late){
                        bool possible=false;
                        ok&=equal(*s,value,width,a,bits[c],possible);
                        if(!possible)continue;
                        count++;peak=max(peak,addr(s->id)-issue);selected|=s->id==path[i];
                        if(s->a!=a||s->len!=width||memcmp(s->bytes.data(),value,width))strict=false;
                    }
                    if(!count)continue;
                    t.eligible++;t.unchanged+=correct;t.agree+=correct&&hazard;
                    if(!ok)continue;
                    t.win++;t.rawWin+=hazard;t.pathWin+=waiting&&selected;t.bad+=!correct;t.verified+=correct;
                    t.lag+=peak;t.pure+=!m.write;t.nonzero+=nonzero;t.far+=peak>3;t.strictWin+=strict;
                }
            }
        }
        if(m.write){
            live.push_back({i,int(m.write),m.store_addr,{}});
            assert(m.write>=1&&m.write<=64);
            memcpy(live.back().bytes.data(),v.bytes+128+4*64,m.write);
            if(live.size()>114)live.pop_front();
        }
    }
    for(int a=0;a<3;a++)for(int b=0;b<4;b++){
        auto&t=stats[a][b];
        cout<<argv[2]<<','<<kinds[a]<<','<<bits[b];
        for(auto v:{t.loads,t.late,t.raw,t.path,t.known,t.unknown,t.knownRaw,t.knownPath,t.mismatch,t.eligible,t.unchanged,t.agree,t.win,t.rawWin,t.pathWin,t.verified,t.lag,t.bad,t.pure,t.nonzero,t.far,t.strictWin})cout<<','<<v;
        cout<<'\n';
    }
}
#endif
