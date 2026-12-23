#include "../../frontier/trace.hh"
#include "../champ.hh"
#include <bit>
#include <algorithm>
#include <deque>
#include <unordered_map>
using namespace std;
static bool closeBy(U x,U y){return x>65535&&y>65535&&x+256>=y&&y+256>=x;}
struct Target{
    U previous=0,delta=0,avd=0;
    int n=0;
    bool easy(U ea,U v){
        bool hit=n&&(previous==v||ea+avd==v||(n>=2&&previous+delta==v));
        delta=v-previous;previous=v;avd=v-ea;n++;return hit;
    }
};
struct Rule{
    U x=0,y=0;int good=0,diff=0;
    void train(U a,U v){
        if(x&&y+a-x==v){
            good=min(127,good+1);diff+=x!=a;
        }else{good=diff=0;}
        x=a;y=v;
    }
    bool reliable()const{return good>=4&&diff>=2&&closeBy(x,y);}
};
struct Node{
    U pc,ea,v;int at,src;bool l1miss;
    int matched=0;
};
using Small=std::array<Rule,4>;
struct Pending{
    int i;Small* table;U v;
    U addr[4]{};
};
#define NUMBERS(F) F(scalar) F(large) F(direct) F(any) F(fresh) F(miss) F(zero) F(good) F(bad) F(plus) F(minus) F(coldgood) F(coldbad) F(missplus) F(missminus) F(liveplus) F(liveminus) F(producerMiss) F(adj)
struct Record{
#define COUNTER(x) U x=0;
    NUMBERS(COUNTER)
#undef COUNTER
    void show()const{
#define COUNTER(x) cout<<","<<x;
    NUMBERS(COUNTER)
#undef COUNTER
    }
};
int main(int argc,char**argv){
    int count=atoi(argv[3]),warm=count/3,lag=argc>4?atoi(argv[4]):64;
    Source source(argv[1]);Rec r;int reg[Regs];std::fill_n(reg,Regs,-1);
    vector<Node> items;
    Cache<64,8> l1;
    unordered_map<U,Target> local;
    unordered_map<U,U> memory;
    unordered_map<U,Small> models;
    deque<Pending> pending;
    array<Record,4> stats{};
    for(int i=0;i<count;i++){
        assert(source.read(r));
        while(!pending.empty()&&pending.front().i+lag<=i){
            auto&p=pending.front();
            for(int k=0;k<4;k++)if(p.addr[k])(*p.table)[k].train(p.addr[k],p.v);
            pending.pop_front();
        }
        int parent=-1;
        for(int j=0;j<r.nin;j++){
            int n=reg[r.in[j]];if(n<0)continue;
            auto&q=items[n];
            if(q.at+256>=i&&r.kind==1&&closeBy(r.ea,q.v)&&parent<n)parent=n;
        }
        bool miss=false;
        if(r.kind==1||r.kind==2){
            miss=!l1.access(r.ea>>6);
            if(r.kind==2)memory.erase(r.ea);
        }
        int node=-1;
        if(r.scalarload()&&r.size==8){
            U v=r.v[0].lo;
            node=items.size();items.push_back({r.pc,r.ea,v,i,parent,miss});
            bool roi=i>=warm;
            bool easy=local[r.pc].easy(r.ea,v);
            auto mt=memory.find(r.ea);bool known=mt!=memory.end()&&mt->second==v;
            memory[r.ea]=v;
            bool live=false;
            for(int k=0;k<31;k++)if(reg[k]>=0&&items[reg[k]].v==v)live=true;
            if(roi)for(auto&s:stats){s.scalar++;s.large+=v>65535;}
            int src=parent;Pending p{i,&models[r.pc],v};
            for(int k=0;k<4;k++){
                auto&s=stats[k];
                if(src<0||items[src].at+256<i)break;
                auto&q=items[src];p.addr[k]=q.ea;
                auto&rule=(*p.table)[k];
                if(roi){
                    s.direct++;
                    bool near=closeBy(q.ea,v);
                    if(near){
                        s.any++;s.fresh+=!easy&&!known;s.miss+=miss&&!easy&&!known;
                        s.zero+=q.ea==v;s.adj+=closeBy(q.ea,r.ea);
                    }
                    if(rule.reliable()){
                        bool hit=rule.y+q.ea-rule.x==v;
                        s.good+=hit;s.bad+=!hit;
                        if(!easy){
                            s.plus+=hit;s.minus+=!hit;
                            if(!known){
                                s.coldgood+=hit;s.coldbad+=!hit;
                                s.missplus+=hit&&miss;s.missminus+=!hit&&miss;
                                s.liveplus+=hit&&!live;s.liveminus+=!hit&&!live;
                                s.producerMiss+=hit&&q.l1miss;
                            }
                        }
                    }
                }
                src=q.src;
            }
            if(parent>=0)pending.push_back(p);
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]<31)reg[r.out[j]]=node;
    }
    cout<<"name,depth,lag,n";
#define PRINT(x) cout<<"," #x;
    NUMBERS(PRINT)
#undef PRINT
    cout<<"\n";
    for(int k=0;k<4;k++){cout<<argv[2]<<","<<k+1<<","<<lag<<","<<count-warm;stats[k].show();cout<<"\n";}
}
