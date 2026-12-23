// A page-prefetch headroom ladder. No real PFN mapping, page-size information or page-walk timing exists in v2.
// All "predictors" in this file are overlap oracles with free arbitration; no page traffic from wrong guesses.
#include "issue26.hh"
using issue::Capture;
struct Page {
    int m=-1,prev=-1,cost=0,neighbor=-1,pc=-1,load=-1,store=-1,line=-1,near=-1,offset=-1;
    int first=0,last=0;bool fresh=false,stack=false;
};
struct Last {
    int n=-1,seen=0;U ea=0,vpn=0,delta=0,pdelta=0;
    int test(const links::Ref&r,int shift){
        U p=r.ea>>shift;
        bool match=seen&&(vpn==p||(seen>=2&&(vpn+pdelta==p||((ea+delta)>>shift)==p)));
        int result=match?n:-1;
        n=r.n;seen++;pdelta=p-vpn;vpn=p;delta=r.ea-ea;ea=r.ea;
        return result;
    }
};
struct Record {
    int d=0,issue=0,t=0,r=0,c=0;
};
struct Offset {
    I diff=0;int run=0;
    void update(I d){run=(diff==d)?std::min(255,run+1):1;diff=d;}
};
enum Policy {NONE,IDEAL,PC,NEIGHBOR,LINE,NEAR,OFFS,LOAD,STORE,VALUE,EASY,PLUS,EASYN,PLUSN,PAGEWALK,NP};
const char* names[]={"none","ideal","pc","adjacent","line","nearline","offset","load","store","value","easy","plus","easynear","plusnear","walkonly"};
struct Stats {
    U accesses=0,miss=0,walk=0,selected=0,early=0,full=0,hidden=0,timelywalk=0,indep=0,distinct=0,stack=0,samepc=0,fresh=0,storesrc=0,mapped=0,wrongline=0;
};
template<int SETS,int WAYS>
int execute(int argc,char**argv){
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int shift=argc>5?atoi(argv[5]):12,walk=argc>6?atoi(argv[6]):48,st=argc>7?atoi(argv[7]):10;
    int limit=argc>8?atoi(argv[8]):2048;bool overlap=argc>9?atoi(argv[9]):false;
    int w=argc>10?atoi(argv[10]):6,rob=argc>11?atoi(argv[11]):320,mem=argc>12?atoi(argv[12]):120,penalty=argc>13?atoi(argv[13]):12;
    assert(st>0&&walk>st&&shift>=12&&shift<30&&limit>0);
    Capture h(argv[1],total,w,rob,mem,penalty,true);
    Cache<SETS,WAYS> tlb;Cache<128,12> stlb;
    auto &q=h.q;
    std::vector<Page> page(total);std::vector<int> witnesses;bool best=argc>15?atoi(argv[15]):false;
    std::unordered_map<U,std::vector<int>> data;
    std::unordered_map<U,int> leaders,touched,evicted;
    std::unordered_map<U,Last> local;
    std::unordered_map<U,std::unordered_map<U,Offset>> off;
    std::unordered_map<U,int> mark;
    for(int i=0;i<q.size();i++){
        const auto&r=q[i];int n=r.n;
        U v=r.ea>>shift;
        if(page[n].m<0){
            auto &z=page[n];z.m=i;z.stack=r.stack;
            z.pc=local[r.pc*2+r.write].test(r,shift);
            z.fresh=!touched.count(v);
            auto victim=tlb.table[v&(SETS-1)].back();
            if(!tlb.access(v)){
                if(victim!=~0ULL)evicted[victim]=n;
                z.cost=stlb.access(v)?st:walk;
                leaders[v]=n;
                int old=evicted.count(v)?evicted[v]:0;
                for(U np:{v-1,v+1}){
                    auto it=touched.find(np);
                    if(it!=touched.end()&&it->second>=old&&it->second+limit>=n)
                        z.neighbor=z.neighbor<0?it->second:std::min(z.neighbor,it->second);
                }
                z.first=witnesses.size();
                auto it=data.find(v);
                if(it!=data.end()){
                    auto &list=it->second;
                    for(auto p=list.rbegin();p!=list.rend();++p){
                        const auto&a=q[*p];if(a.n<old||a.n+limit<n)break;
                        if(a.n>=n)continue;
                        if(best)witnesses.push_back(*p);
                        (a.write?z.store:z.load)=*p;
                        if(a.v>>6==r.ea>>6)z.line=*p;
                        I line=I(a.v>>6)-I(r.ea>>6);if(std::abs(line)<=1)z.near=*p;
                    }
                }
                z.last=witnesses.size();if(!best&&z.pc<old)z.pc=-1;
            }else{
                auto at=leaders.find(v);
                if(at!=leaders.end()&&at->second+rob>=n)z.prev=at->second;
            }
            // Secondary "easy" witness: prior target-PC × source-PC stable offset. Optimistic feedback.
            auto &table=off[2*r.pc+r.write];
            for(int j=i-1;j>=0&&j>=i-64;j--){
                auto &a=q[j];if(a.size!=8)continue;
                auto key=a.pc*2+a.write;
                if(mark[key]==i+1)continue;
                mark[key]=i+1;
                I d=I(r.ea-a.v);
                if(d< -4096||d>4096){
                    auto f=table.find(key);if(f!=table.end())f->second.run=0;
                    continue;
                }
                auto &rel=table[key];
                if(z.cost&&rel.run>=4&&rel.diff==d)z.offset=j;
                rel.update(d);
            }
            touched[v]=n;
        }
        if(r.size==8&&r.v>=65536)data[r.v>>shift].push_back(i);
    }
    std::vector<Record> a(total);
    std::cout<<"program,roi,pagebits,walk,stlb,limit,overlap,width,rob,mem,penalty,tlb,policy,cycles,accesses,miss,walks,selected,early,full,hidden,timelywalk,indep,distinct,stack,samepc,fresh,storesrc,mapped,wrongline\n";
    for(int m=0;m<NP;m++){
        Stats s;int front=0;
        for(int n=0;n<total;n++){
            auto &u=a[n];auto &o=h.ops[n];auto &z=page[n];u={};
            bool measure=n>=warm;
            u.d=std::max({front,n?a[n-1].d:0,n>=w?a[n-w].d+1:0,n>=rob?a[n-rob].c+1:0});
            int issue=u.d+2;
            for(auto x:o.src)if(x>=0)issue=std::max(issue,a[x].r);
            for(auto x:o.raw)if(x>=0)issue=std::max(issue,a[x].r);
            u.issue=issue;
            if(z.m>=0&&measure)s.accesses++;
            if(z.cost){
                auto &r=q[z.m];
                bool walkmiss=z.cost==walk;
                auto eta=[&](int x){return x<0?INT_MAX:a[q[x].n].r+1;};
                int pc=z.pc<0?INT_MAX:std::max(u.d,a[z.pc].issue+1);
                int near=z.neighbor<0?INT_MAX:a[z.neighbor].issue+1;
                int line=eta(z.line),neighborline=eta(z.near),ofs=eta(z.offset);
                int load=eta(z.load),store=eta(z.store),li=z.load,si=z.store;
                for(int j=z.first;j<z.last;j++){
                    int x=witnesses[j];auto &src=q[x];int due=eta(x);
                    if(src.write&&due<store){store=due;si=x;}
                    if(!src.write&&due<load){load=due;li=x;}
                    I dist=I(src.v>>6)-I(r.ea>>6);
                    if(!dist)line=std::min(line,due);
                    if(std::abs(dist)<=1)neighborline=std::min(neighborline,due);
                }
                int value=std::min(load,store);
                int easy=std::min({pc,near,line,ofs}),easyn=std::min(easy,neighborline);
                int start=INT_MAX;
                switch(m){
                    case IDEAL:start=issue-z.cost;break;
                    case PC:start=pc;break;
                    case NEIGHBOR:start=near;break;
                    case LINE:start=line;break;
                    case NEAR:start=neighborline;break;
                    case OFFS:start=ofs;break;
                    case LOAD:start=load;break;
                    case STORE:start=store;break;
                    case VALUE:start=value;break;
                    case EASY:start=easy;break;
                    case PLUS:start=std::min(easy,value);break;
                    case EASYN:start=easyn;break;
                    case PLUSN:start=std::min(easyn,value);break;
                    case PAGEWALK:if(walkmiss)start=value;break;
                    default:break;
                }
                u.t=std::min(start,issue)+z.cost;
                if(measure){
                    s.miss++;s.walk+=walkmiss;
                    if(start!=INT_MAX){
                        s.selected++;
                        if(start<issue){
                            int cover=std::min(z.cost,issue-start);
                            s.early++;s.hidden+=cover;s.full+=cover==z.cost;s.timelywalk+=walkmiss;s.fresh+=z.fresh;
                            s.stack+=z.stack;s.indep+=value<easyn&&value<issue;
                            int x=load<=store?li:si;
                            if(x>=0){
                                auto &src=q[x];
                                s.samepc+=r.pc==src.pc;s.storesrc+=src.write;
                                s.distinct+=(src.ea>>shift)!=(r.ea>>shift);
                                s.mapped+=src.n+rob<=n;s.wrongline+=src.v>>6!=r.ea>>6;
                            }
                        }
                    }
                }
            }else if(z.prev>=0)u.t=a[z.prev].t;
            int out=issue+o.lat;
            if(o.load&&!overlap)out=std::max(out,u.t+std::max(0,o.lat-4));
            else out=std::max(out,u.t);
            if(o.leader>=0)out=std::max(out,a[o.leader].r);
            u.r=out;u.c=std::max({out+1,n?a[n-1].c:0,n>=w?a[n-w].c+1:0});
            if(o.miss&&penalty>0)front=std::max(front,u.r+penalty);
        }
        auto cycles=a.back().c-a[warm-1].c;
        std::cout<<argv[2]<<","<<total-warm<<","<<shift<<","<<walk<<","<<st<<","<<limit<<","<<overlap<<","<<w<<","<<rob<<","<<mem<<","<<penalty<<","<<SETS*WAYS<<","<<names[m]<<","<<cycles;
        for(U x:{s.accesses,s.miss,s.walk,s.selected,s.early,s.full,s.hidden,s.timelywalk,s.indep,s.distinct,s.stack,s.samepc,s.fresh,s.storesrc,s.mapped,s.wrongline})std::cout<<","<<x;
        std::cout<<"\n";
    }
    return 0;
}
int main(int argc,char**argv){
    assert(argc>=3);
    int entries=argc>14?atoi(argv[14]):96;
    if(entries==96)return execute<16,6>(argc,argv);
    if(entries==128)return execute<16,8>(argc,argv);
    if(entries==64)return execute<16,4>(argc,argv);
    return 2;
}
