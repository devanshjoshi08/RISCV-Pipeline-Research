#include "../champ.hh"
#include "cbp2016_tage_sc_l.h"
#include <zlib.h>
#include <bit>
struct Hist {
    U last=0,stride=0;
    int n=0,stamp=-1;
    bool update(U ea){
        bool r=(n&&(last>>6)==(ea>>6))||(n>=2&&((last+stride)>>6)==(ea>>6));
        stride=ea-last;last=ea;n++;return r;
    }
};
struct Roots {
    int ids[4]={-1,-1,-1,-1};
    void add(int x){
        if(x<0)return;
        for(auto&y:ids){if(x==y)return;if(y<0){y=x;return;}}
    }
    void merge(const Roots&r){for(auto x:r.ids)add(x);}
    bool has(int n)const{for(auto y:ids)if(y==n)return true;return false;}
    bool overlap(const Roots&r)const{for(auto x:ids)if(x>=0&&r.has(x))return true;return false;}
};
struct Event {
    U ea,pc;
    int n,issue,depth,id;
    Roots parents;
    bool simple,cold,write,high;
};
struct Link {
    U x=0,y=0;
    int shift=0,streak=0;
    static U scale(U a,int sh){return sh>=0?a<<sh:a>>-sh;}
    U predict(U a)const{return y+scale(a,shift)-scale(x,shift);}
    static I diff(U a,U b){return I(a-b);}
    void update(U a,U b){
        if(x==0){x=a;y=b;return;}
        I dx=diff(a,x),dy=diff(b,y);
        if(!dx&&!dy)return;
        if(dx&&dy&&((dx<0)==(dy<0))){
            int sh=int(std::bit_width(U(std::abs(dy))))-int(std::bit_width(U(std::abs(dx))));
            int best=99;U err=~0ULL;
            for(int k: {sh,sh-1,sh+1}){
                if(k<-8||k>8)continue;
                U d=std::abs(diff(scale(a,k)-scale(x,k),dy));
                if(d<err){best=k;err=d;}
            }
            if(err<=8&&std::abs(dx)>=16&&std::abs(dy)>=16){
                streak=best==shift?std::min(255,streak+1):1;shift=best;
            }else if(!streak||std::abs(diff(predict(a),b))>8)streak=0;
        }else if(!streak||std::abs(diff(predict(a),b))>8)streak=0;
        x=a;y=b;
    }
};
#define METRICS(F) F(total) F(simple) F(cold) F(base) F(scaled) F(left) F(right) F(extra) F(fresh) F(lead4) F(lead12) F(lead36) F(shared) F(dependent) F(regular) F(irregular) F(high) F(samepage) F(independent) F(payload) F(rare) F(gross) F(opps) F(tries)
struct Stats{
#define STAT(x) U x=0;
    METRICS(STAT)
#undef STAT
    void show(const char*name,int roi,int level,int cycles,int cut,int depth,int cond,int errors)const{
        std::cout<<name<<","<<roi<<","<<level<<","<<cycles<<","<<cut<<","<<depth<<","<<cond<<","<<errors;
#define VALUES(x) std::cout<<","<<x;
        METRICS(VALUES)
#undef VALUES
        std::cout<<"\n";
    }
};
struct Good{
    bool base=false,left=false,right=false,scaled=false,regular=false,irregular=false,overlap=false,parent=false,high=false,indep=false,near=false,cold=false,payload=false;
    int lead=0,attempts=0;
    void offer(const Event&src,const Event&target,const Link&l,int cut){
        if(l.streak<cut)return;
        attempts+=l.shift!=0;
        if((l.predict(src.ea)>>6)!=(target.ea>>6))return;
        if(!l.shift){base=true;return;}
        scaled=true;left|=l.shift>0;right|=l.shift<0;
        int gap=target.issue-src.issue;
        if(gap<=0)return;
        lead=std::max(lead,gap);
        regular|=src.simple;irregular|=!src.simple;
        bool share=src.parents.overlap(target.parents),chain=target.parents.has(src.n);
        overlap|=share;parent|=chain;
        high|=src.high||target.high;near|=(src.ea>>12)==(target.ea>>12);
        indep|=gap>=12&&!share&&!chain&&!src.simple;
        cold|=src.cold;
        payload|=gap>=12&&!src.simple&&(share||chain);
    }
    void record(Stats&s,const Event&t)const{
        s.total++;s.simple+=t.simple;s.cold+=t.cold;s.base+=base;s.scaled+=scaled;s.left+=left;s.right+=right;
        s.opps+=attempts>0;s.tries+=attempts;
        if(t.simple||base||!scaled)return;
        s.extra++;s.fresh+=t.cold;s.lead4+=lead>=4;s.lead12+=lead>=12;s.lead36+=lead>=36;
        s.shared+=overlap;s.dependent+=parent;s.regular+=regular;s.irregular+=irregular;
        s.high+=high;s.samepage+=near;s.independent+=indep;s.payload+=payload;s.rare+=indep&&t.cold;
        s.gross+=std::min(std::max(0,lead-3),t.depth==1?8:t.depth==2?32:t.depth==3?116:0);
    }
};
std::vector<Inst> decode(const char*file,int total){
    if(std::string(file).find(".xzprefix")!=std::string::npos)return read_records(file,total);
    std::vector<Inst> v(total);
    gzFile gz=gzopen(file,"rb");assert(gz);
    int bytes=gzread(gz,v.data(),total*sizeof(Inst));gzclose(gz);
    if(bytes!=total*sizeof(Inst))throw std::runtime_error("short gzip prefix");
    return v;
}
int main(int argc,char**argv){
    assert(argc>=3);int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000,cut=argc>5?atoi(argv[5]):4,depth=argc>6?atoi(argv[6]):32;
    int penalty=argc>7?atoi(argv[7]):12;
    auto trace=decode(argv[1],total);
    Cache<64,8> l1;Cache<1024,8> l2;Cache<4096,16> llc;
    std::unordered_map<U,int> stores,fill,ids;
    std::unordered_map<U,Link> links;
    std::vector<Hist> hist;
    std::deque<Event> recent;
    auto&bp=cbp2016_tage_sc_l;bp.setup();
    int cond=0,errors=0,front=0,issued[256]={},w=6,rob=320;
    Roots roots[256];
    std::vector<int> retired(total);
    std::array<Stats,4> stats;
    std::array<int,320> prior{};
    for(int n=0;n<total;n++){
        auto&r=trace[n];assert(r.ip&&r.br<=1&&r.tk<=1);
        bool roi=n>=warm;
        int cycle=std::max({front,n?prior[(n-1)%rob]:0,n>=w?prior[(n-w)%rob]+1:0,n>=rob?retired[n-rob]+1:0});
        prior[n%rob]=cycle;
        int ready=cycle+2;Roots inputs;
        for(auto x:r.src)if(x&&x!=26){ready=std::max(ready,issued[x]);inputs.merge(roots[x]);}
        int done=ready+1;bool read=false;
        for(int k=0;k<6;k++){
            bool write=k>=4;U ea=write?r.wr[k-4]:r.rd[k];if(!ea)continue;
            int t=ready;
            if(!write){auto it=stores.find(ea);if(it!=stores.end())t=std::max(t,it->second);}
            U line=ea>>6,key=r.ip*8+k;
            auto [it,inserted]=ids.try_emplace(key,ids.size());if(inserted)hist.emplace_back();
            int id=it->second;
            bool simple=hist[id].update(ea);
            bool cold=!fill.contains(line);
            bool h1=l1.access(line),h2=h1||l2.access(line),h3=h2||llc.access(line);
            int level=h1?0:h2?1:h3?2:3;
            int lat=h1?4:h2?12:h3?36:120;
            if(!h1)fill[line]=t+lat;
            else lat=std::max(lat,fill[line]-t);
            while(!recent.empty()&&(recent.front().n+128<n||recent.size()>depth))recent.pop_front();
            Event e{ea,r.ip,n,t,level,id,inputs,simple,cold,write,ea>0xffffffffULL};
            if(!write){
                Good g;
                int stamp=n*8+k;
                for(auto at=recent.rbegin();at!=recent.rend();++at){
                    if(at->n>=n||at->pc==e.pc||hist[at->id].stamp==stamp)continue;
                    hist[at->id].stamp=stamp;
                    U pair=(U(id)<<32)|at->id;
                    auto &l=links[pair];g.offer(*at,e,l,cut);l.update(at->ea,e.ea);
                }
                if(roi)g.record(stats[level],e);
                read=true;done=std::max(done,t+lat);
            }else stores[ea]=done;
            recent.push_back(e);
        }
        bool fold=r.has(6,true)&&(r.br||r.wr[0]||r.rd[0]);
        for(auto x:r.dst)if(x&&x!=26&&!(fold&&x==6)){
            issued[x]=done;roots[x]=inputs;
            if(read){roots[x]=Roots{};roots[x].add(n);}
        }
        retired[n]=std::max({done+1,n?retired[n-1]:0,n>=w?retired[n-w]+1:0});
        if(r.br){
            int ty=r.brtype();U next=n+1<total?trace[n+1].ip:r.ip+1;
            if(ty==1){
                bool p=bp.predict(n,0,r.ip);
                bp.history_update(n,0,r.ip,1,p,r.tk,next);
                bp.update(n,0,r.ip,r.tk,p,next);
                if(roi){cond++;errors+=p!=r.tk;}
                if(p!=r.tk&&penalty)front=done+penalty;
            }else bp.TrackOtherInst(r.ip,ty,r.tk,r.tk,next);
        }
    }
    std::cout<<"name,roi,level,cycles,cut,depth,cond,errors";
#define NAME(x) std::cout<<"," #x;
    METRICS(NAME)
#undef NAME
    std::cout<<"\n";
    for(int l=0;l<4;l++)stats[l].show(argv[2],total-warm,l,retired.back()-retired[warm-1],cut,depth,cond,errors);
}
