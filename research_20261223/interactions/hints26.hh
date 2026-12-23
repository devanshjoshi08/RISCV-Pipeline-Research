#pragma once
#include "early26.hh"
using namespace fill;
namespace summary {
struct Seen {
    int recent[64]={};
    int lastread=-1;
};
struct CaptureHint {
    int latest=-1,previous=-1;bool before=false,store=false,exact=false,addr=false,abc=false,abcok=false,abcunchanged=false,prior_line=false;
};
struct Occurrence {
    int n=-1,source=-1;
    bool taken=false;
};
struct Map {
    const hint::Index&i;
    std::vector<CaptureHint> prior;
    std::vector<std::vector<CaptureHint>> bybranch;
    Map(const char*file,const hint::Index&idx):i(idx),prior(i.c.total),bybranch(i.c.total){
        std::unordered_map<U,Seen> m;
        auto&h=i.d.h;
        for(int j=0;j<h.q.size();j++){
            auto&r=h.q[j];auto&s=prior[r.n];
            if(!r.write&&r.valid()){
                s.prior_line=m.contains(r.ea>>6);s.previous=m[r.ea>>6].lastread;
                bool complete=true,exact=true;
                for(int k=0;k<r.size;k++){
                    U q=r.ea+k;int prev=m[q>>6].recent[q&63]-1;
                    if(prev<0){complete=false;continue;}
                    auto &x=h.q[prev];assert(x.n<r.n);
                    s.store|=x.write;
                    if(x.write&&x.n>=s.previous)s.previous=-1;
                    s.latest=std::max(s.latest,x.n);
                    if(!x.valid()||((r.v>>(8*k))&255)!=((x.v>>(8*(q-x.ea)))&255))exact=false;
                    if(x.ea==r.ea&&x.size==r.size)s.addr=true;
                }
                s.before=complete;
                s.exact=complete&&exact;
            }
            for(int k=0;k<r.size;k++){
                U q=r.ea+k;auto &row=m[q>>6];row.recent[q&63]=j+1;if(!r.write)row.lastread=r.n;
            }
        }
        std::unordered_map<U,Occurrence> last;
        std::unordered_map<U,int> writes;
        iterate26(file,i.c.total,[&](const V2&v,int n){
            for(int j=0;j<2;j++){
                U ea=v.r.wr[j];if(!ea)continue;
                for(int k=0;k<v.ws[j];k++)writes[ea+k]=n+1;
            }
            if(!h.ops[n].cond)return;
            for(auto &g:i.rows[n].candidates){
                auto s=prior[g.n];
                auto &r=h.q[h.ops[g.n].first];
                U key=links::mix(v.r.ip)^links::mix(r.ea);
                auto it=last.find(key);
                if(it!=last.end()&&it->second.n+320<g.n){
                    auto&a=it->second;
                    s.abc=true;s.abcok=a.taken==v.r.tk;s.abcunchanged=true;
                    for(int k=0;k<r.size;k++){
                        auto st=writes.find(r.ea+k);if(st!=writes.end()&&st->second>a.source)s.abcunchanged=false;
                    }
                }
                bybranch[n].push_back(s);
            }
            for(auto &g:i.rows[n].candidates){
                auto &r=h.q[h.ops[g.n].first];
                U key=links::mix(v.r.ip)^links::mix(r.ea);
                last[key]={n,g.n,bool(v.r.tk)};
            }
        });
    }
};
enum Mode{BASE,ANY,KNOWN,KNOWNEXACT,COLD,LINE,PAST,PASTZERO,PASTNZ,WRITTEN,READ,ZERO,FRESH,ABC,ABCUNC,UNION,EXTRA,NONZERO,PRIORLINE,PRIORNZ,PRIORNEW,PREV16,PREV64,PREV256,END};
const char*names[]={"base","any","known","exact","cold","line","past","pastzero","pastnz","written","read","zero","fresh","abc","unchanged","union","extra","nonzero","priorline","priornz","priornew","prev16","prev64","prev256"};
struct Trial:Observer{
    const Map&m;int wait,mode;
    U redirects=0,near=0,bit=0,known=0,observed=0,stored=0,exact=0,abc=0,abcok=0,unchanged=0,zero=0,line=0,bitnz=0,nosame=0;
    int seen=-1;
    Trial(const Map&map,int latency,int policy):m(map),wait(latency),mode(policy){}
    void redirect(Kernel&k)override{
        int n=k.recovery;bool roi=n>=m.i.c.warm;
        auto &row=m.i.rows[n];bool any=false,visible=false;
        for(int j=0;j<row.candidates.size();j++){
            auto &g=row.candidates[j];auto &s=m.bybranch[n][j];
            auto &v=k.info[g.n];
            if(!v.issued||v.out||v.issued+wait>k.tick)continue;
            auto &r=m.i.d.h.q[m.i.d.h.ops[g.n].first];
            if(!r.valid())continue;
            visible=true;
            bool old=s.before&&s.latest+320<g.n;
            bool ctl=s.abc&&s.abcok;
            bool history=s.previous>=0&&s.previous+320<g.n;
            bool other=g.b&&history&&!ctl&&!s.before;
            if(roi&&seen!=n){
                near++;bit+=g.b;known+=old;observed+=s.before;stored+=old&&s.store;
                exact+=old&&s.exact;abc+=s.abc;abcok+=ctl;unchanged+=ctl&&s.abcunchanged;
                zero+=g.z;line+=s.prior_line;bitnz+=g.b&&r.v;nosame+=old&&g.b&&!ctl;
            }
            switch(mode){
                case BASE:break;
                case ANY:any=true;break;
                case KNOWN:any|=old;break;
                case KNOWNEXACT:any|=old&&s.exact;break;
                case COLD:any|=!s.before;break;
                case LINE:any|=!s.prior_line;break;
                case PAST:any|=old&&s.exact&&g.b;break;
                case PASTZERO:any|=old&&s.exact&&g.z;break;
                case PASTNZ:any|=old&&s.exact&&g.b&&r.v;break;
                case WRITTEN:any|=old&&s.exact&&g.b&&s.store;break;
                case READ:any|=old&&s.exact&&g.b&&!s.store;break;
                case ZERO:any|=g.b&&!r.v;break;
                case FRESH:any|=g.b;break;
                case ABC:any|=ctl;break;
                case ABCUNC:any|=ctl&&s.abcunchanged;break;
                case UNION:any|=ctl||(old&&s.exact&&g.b);break;
                case EXTRA:any|=!ctl&&old&&s.exact&&g.b;break;
                case NONZERO:any|=!ctl&&old&&s.exact&&g.b&&r.v;break;
                case PRIORLINE:any|=g.b&&history;break;
                case PRIORNZ:any|=g.b&&history&&r.v;break;
                case PRIORNEW:any|=other;break;
                case PREV16:any|=other&&s.previous+16384>=g.n;break;
                case PREV64:any|=other&&s.previous+65536>=g.n;break;
                case PREV256:any|=other&&s.previous+262144>=g.n;break;
            }
        }
        if(visible)seen=n;
        if(any){if(roi)redirects++;k.recovery=-1;k.allowed=k.tick+m.i.c.penalty;}
    }
};
}
