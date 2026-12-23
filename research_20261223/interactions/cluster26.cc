#include "early26.hh"
using namespace fill;
#define CLST(F) F(conditions) F(errors) F(pairs) F(second) F(same_source) F(errors_same) F(same_address) F(errors_addr) F(same_line) F(errors_line) F(same_pc) F(errors_pc) F(triggered) F(used) F(used_wait)
struct Tally {
#define DATA(x) U x=0;
    CLST(DATA)
#undef DATA
};
int main(int argc,char**argv){
    assert(argc>=3);Config c;if(argc>3)c.total=atoi(argv[3]);if(argc>4)c.warm=atoi(argv[4]);
    Dataset d(argv[1],c);hint::Index ix(argv[1],d,c);Policy base{"broadcast",ALL,0};
    std::vector<int> errors;std::vector<bool> waiting(c.total);
    int elapsed=0;
    {
        Kernel k(d,c,base);elapsed=k.run();
        for(int n=0;n<c.total;n++)if(d.h.ops[n].miss){
            errors.push_back(n);
            for(auto&g:ix.rows[n].candidates){auto&v=k.info[g.n];if(v.out>std::max(v.issued+4,k.info[n].dis+1))waiting[n]=true;}
        }
    }
    std::cout<<"name,roi,mode,cycles,ref";
#define NAME(x) std::cout<<"," #x;
    CLST(NAME)
#undef NAME
    std::cout<<"\n";
    for(int span:{16,64,128}){
        for(int policy:{0,1,2,3,4}){
            for(int n:errors)d.h.ops[n].miss=true;
            Tally t;
            int last=-1;
            auto read=[&](int n)->const Ref&{return d.h.q[d.h.ops[n].first];};
            for(int n=0;n<c.total;n++){
                auto&o=d.h.ops[n];if(!o.cond)continue;
                bool roi=n>=c.warm;
                if(roi){t.conditions++;t.errors+=o.miss;}
                if(last>=0&&n-last<=span){
                    bool same=false,addr=false,line=false,pc=false;
                    for(auto &a:ix.rows[last].candidates)for(auto &b:ix.rows[n].candidates){
                        auto &x=read(a.n),&y=read(b.n);
                        if(!x.valid()||!y.valid())continue;
                        same|=a.n==b.n;
                        addr|=x.ea==y.ea&&x.size==y.size;
                        line|=(x.ea>>6)==(y.ea>>6);
                        pc|=x.pc==y.pc;
                    }
                    if(roi){
                        t.pairs++;t.second+=o.miss;t.same_source+=same;t.errors_same+=same&&o.miss;
                        t.same_address+=addr;t.errors_addr+=addr&&o.miss;t.same_line+=line;t.errors_line+=line&&o.miss;
                        t.same_pc+=pc;t.errors_pc+=pc&&o.miss;t.triggered+=waiting[last]&&o.miss;
                    }
                    bool fix=policy==1?same:policy==2?addr:policy==3?line:policy==4;
                    if(fix&&o.miss){
                        o.miss=false;
                        if(roi){t.used++;t.used_wait+=waiting[last];}
                    }
                }
                if(o.miss)last=n;
            }
            int cycles=elapsed;
            if(policy){Kernel k(d,c,base);cycles=k.run();}
            std::cout<<argv[2]<<","<<c.total-c.warm<<","<<std::array<const char*,5>{"none","same","address","line","perfect"}[policy]<<span<<","<<cycles<<","<<elapsed;
#define NUM(x) std::cout<<","<<t.x;
            CLST(NUM)
#undef NUM
            std::cout<<"\n";
        }
    }
}
