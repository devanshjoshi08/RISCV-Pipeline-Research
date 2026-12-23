#include "early26.hh"
using namespace fill;
namespace peer {
enum Rule{NONE,LINE,VERSION,REUSE,SHARED,AFTER,DISJOINT,CLEAN,NEW,BIT,ZERO,EARLY,NOALIAS,END};
const char *names[]={"base","line","version","reuse","shared","after","disjoint","clean","new","bit","zero","early","noalias"};
struct Meta {int epoch=0,previous=-1;};
struct Pair {
    bool share=false,line=false,version=false,exact=false,eligible=false,after=false,diff=false,clean=false,recent=false,bit=false,zero=false,prior=false,active=false,stack=false;
    bool accepts(int policy)const{
        switch(policy){
            case NONE:return false;
            case LINE:return line;
            case VERSION:return version;
            case REUSE:return exact;
            case SHARED:return share;
            case AFTER:return after;
            case DISJOINT:return diff;
            case CLEAN:return clean&&!share;
            case NEW:return clean&&!share&&!recent;
            case BIT:return bit&&!share;
            case ZERO:return zero&&!share;
            case EARLY:return prior;
            case NOALIAS:return clean&&!share&&!stack;
        }
        return false;
    }
};
struct Index {
    const Dataset&d;const Config&c;const hint::Index&i;
    std::vector<Meta> info;
    std::vector<int> errors;
    const Ref&ref(int n)const{return d.h.q[d.h.ops[n].first];}
    Index(const Dataset &ds,const Config&cfg,const hint::Index&ix):d(ds),c(cfg),i(ix),info(c.total){
        std::unordered_map<U,int> writes,loads;
        for(auto&r:d.h.q){
            if(r.write){
                for(U x=r.ea>>6;x<=((r.ea+r.size-1)>>6);x++)writes[x]=r.n+1;
            }else{
                U key=r.ea*64+r.size;
                info[r.n].epoch=writes[r.ea>>6];
                auto it=loads.find(key);
                if(it!=loads.end())info[r.n].previous=it->second;
                loads[key]=r.n;
            }
        }
        for(int n=0;n<c.total;n++)if(d.h.ops[n].miss)errors.push_back(n);
    }
    Pair test(int last,int n)const{
        Pair p;
        auto &src=i.rows[last].candidates,&dst=i.rows[n].candidates;
        for(auto &b:dst){
            auto &y=ref(b.n);if(!y.valid())continue;
            bool overlap=false,captured=false;
            for(auto&a:src){
                auto &x=ref(a.n);if(!x.valid()||(x.ea>>6)!=(y.ea>>6))continue;
                p.line=true;p.share|=a.n==b.n;
                p.stack|=x.stack||y.stack;
                bool same=x.ea==y.ea&&x.size==y.size;
                overlap|=x.ea<y.ea+y.size&&y.ea<x.ea+x.size;
                if(info[a.n].epoch!=info[b.n].epoch)continue;
                if((x.ea>>6)!=((x.ea+x.size-1)>>6)||(y.ea>>6)!=((y.ea+y.size-1)>>6))continue;
                p.version=true;p.exact|=same;
                if(b.n<=last){p.prior=true;continue;}
                p.after=true;
                if(x.ea>=y.ea+y.size||y.ea>=x.ea+x.size){p.diff=true;captured=true;}
            }
            if(!captured||overlap)continue;
            p.clean=true;p.bit|=b.b;p.zero|=b.z;
            p.recent|=info[b.n].previous>=std::max(0,last-128);
        }
        return p;
    }
};
}
int main(int argc,char**argv){
    assert(argc>=3);Config c;if(argc>3)c.total=atoi(argv[3]);if(argc>4)c.warm=atoi(argv[4]);int span=argc>5?atoi(argv[5]):64;
    Dataset d(argv[1],c);hint::Index ix(argv[1],d,c);peer::Index m(d,c,ix);
    Policy base{"broadcast",ALL,0};
    std::cout<<"name,roi,mode,cycles,span,errors,near,line,version,exact,share,after,diff,clean,fresh,bit,zero,used\n";
    for(int mode=0;mode<peer::END;mode++){
        for(int n:m.errors)d.h.ops[n].miss=true;
        int last=-1;U errors=0,near=0,line=0,version=0,exact=0,share=0,after=0,diff=0,clean=0,fresh=0,bit=0,zero=0,used=0;
        for(int n:m.errors){
            bool roi=n>=c.warm;
            if(roi)errors++;
            if(last>=0&&n<=last+span){
                auto p=m.test(last,n);
                if(roi){
                    near++;line+=p.line;version+=p.version;exact+=p.exact;share+=p.share;after+=p.after;
                    diff+=p.diff;clean+=p.clean&&!p.share;fresh+=p.clean&&!p.share&&!p.recent;bit+=p.bit&&!p.share;zero+=p.zero&&!p.share;
                }
                if(p.accepts(mode)){
                    d.h.ops[n].miss=false;
                    if(roi)used++;
                    continue;
                }
            }
            last=n;
        }
        Kernel k(d,c,base);int elapsed=k.run();
        std::cout<<argv[2]<<","<<c.total-c.warm<<","<<peer::names[mode]<<","<<elapsed<<","<<span;
        for(U v:{errors,near,line,version,exact,share,after,diff,clean,fresh,bit,zero,used})std::cout<<","<<v;
        std::cout<<"\n";
    }
}
