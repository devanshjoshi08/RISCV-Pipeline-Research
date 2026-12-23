#include "../../frontier/cut/model.hh"
#include "family.hh"
using namespace cut;
constexpr U site=0xfffff0d55ef8,center=0xfffff0d55e94;
struct Offer {int source=0,expiry=0;};
struct Stride{U line=0;int delta=0,conf=0;};
struct Outcome {int left=0,right=0,threshold=0;bool valid=false,lo=false,ro=false,same=false;};
struct Offers {
    vector<int> source;
    unordered_map<U,Offer>live;
    int calls=0,launched=0,used=0;
    explicit Offers(int size):source(size+1){}
    void add(U line,int i,int serial){
        calls++;auto &s=live[line];
        if(!s.source||s.expiry<serial){s={i,serial+64};launched++;}
    }
    void check(U line,int i,int serial,bool missed){
        auto it=live.find(line);if(it==live.end())return;auto&s=it->second;
        if(missed&&s.source&&s.expiry>=serial){source[i]=s.source;used++;}
        s={};
    }
};
int main(int argc,char**argv){
    int n=atoi(argv[3]),warm=atoi(argv[4]);
    Graph g(n,384,6,10,2);g.read(argv[1],false,false);
    map<string,Offers> offer;
    for(auto label:{"none","next","next2","pc","union","row","allL2","allL1"})
        offer.try_emplace(label,n);
    unordered_map<U,Stride> train;
    vector<Outcome> results(n+1);
    vector<bool> load(n+1,false);
    Source src(argv[1]);Rec r;
    int at[Regs]={};U val[Regs]={};
    U next=0;int serial=0,cases=0,bad=0,gaps=0,available=0,revFlags=0,liveOut=0;
    bool pending=false;
    U prevNz=0;
    constexpr int guards[]={8,12};
    for(int i=1;i<=n;i++){
        if(!src.read(r)||r.pc!=g.recs[i].pc)abort();
        if(next!=r.pc){fill_n(at,Regs,0);pending=false;gaps++;}
        next=r.br()?r.target:r.pc+4;
        if(pending){
            if(find(r.in,r.in+r.nin,64)!=r.in+r.nin){liveOut++;pending=false;}
            if(find(r.out,r.out+r.nout,64)!=r.out+r.nout)pending=false;
        }
        if(r.kind==1){
            load[i]=true;
            U line=r.ea>>6;
            bool missed=g.recs[i].lat>4;
            serial+=missed;
            for(auto&[name,b]:offer)b.check(line,i,serial,missed);
            if((line&63)!=63)for(string key:{"next","next2","union"})offer.at(key).add(line+1,i,serial);
            if((line&63)<62)offer.at("next2").add(line+2,i,serial);
            if(r.pc==center)for(int off:{-999,1,1001})offer.at("row").add(line+off,i,serial);
            auto&a=train[r.pc];if(a.line&&a.line!=line){
                int64_t delta=(int64_t)(line-a.line);
                a.conf=a.delta==delta?min(7,a.conf+1):1;
                a.delta=abs(delta)<=63?(int)delta:0;
                if(a.delta&&a.conf>=2&&(line>>6)==((line+a.delta)>>6))
                    for(string key:{"pc","union"})offer.at(key).add(line+a.delta,i,serial);
            }
            a.line=line;
        }
        if(r.pc==site+4){
            cases++;
            assert(r.kind==3&&r.nin==1&&r.in[0]==64);
            if(i>2&&at[64]==i-1&&at[5]&&at[6]&&at[7]&&g.recs[i-1].pc==site&&g.recs[i-2].pc==site-4){
                available++;
                auto&o=results[i];o.left=at[7];o.right=at[6];o.threshold=at[5];o.valid=true;
                o.lo=o.ro=o.same=true;
                bool differs=false;
                for(int guard:guards)for(bool wide:{false,true}){
                    fam::Rule rule{guard,4,-1,wide,false,false};
                    auto A=rule.calc({val[5],val[7]}),B=rule.calc({val[5],val[6]});
                    if(A!=prevNz||rule.predict({val[5],val[6],A})!=int(val[64]))o.valid=false;
                    int rev=rule.predict({val[5],val[7],B});
                    differs|=rev!=int(val[64]);
                    for(int branch:{9,13}){
                        bool l=fam::test(branch,A),right=fam::test(branch,B);
                        bool decision=fam::test(branch,val[64]);
                        o.valid&=decision==r.taken && fam::test(branch,rev)==decision && (l||right)==decision;
                        o.lo&=l;o.ro&=right;o.same&=B==4;
                    }
                }
                if(!o.valid){bad++;o={};}
                else if(differs){revFlags++;pending=true;}
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){
            if(r.out[j]==64)prevNz=val[64];
            at[r.out[j]]=i;val[r.out[j]]=r.v[j].lo;
        }
    }
    if(bad)cerr<<"Excluded inconsistent samples "<<bad<<'\n';
    cout<<"name,scheme,mode,n,cycles,cases,available,bad,reverse_flags,liveout,launch,matched,hit,partial,branch,miss,old,data,whole,advance,lead,over4,over20,over100\n";
    vector<Time> t(n+1);vector<int> issue(n+1);
    for(auto&[name,b]:offer){
        for(string policy:{"ref","old","data","both","cost","whole","reverse"}){
            int advance=0,lead=0,full=0,partial=0,branch=0,misses=0,old=0,data=0,whole=0,over4=0,over20=0,over100=0;
            for(int i=1;i<=n;i++){
                auto&r=g.recs[i];auto&a=results[i];
                auto z=g.step(i,t);
                int start=z.ren+2;
                for(int j=0;j<r.parents;j++)start=max(start,t[r.producer[j]].done);
                issue[i]=start;
                int service=r.lat;
                if(load[i]){
                    if(name=="allL1")service=4;
                    if(name=="allL2")service=min(13,service);
                    if(int origin=b.source[i]){
                        assert(origin<i&&r.lat>4&&load[origin]);
                        service=min(service,max(4,issue[origin]+int(r.lat)-start));
                        if(i>warm){full+=service==4;partial+=service>4&&service<int(r.lat);}
                    }
                }
                if(service!=r.lat){
                    z.done=start+service;
                    if(r.store)z.done=max(z.done,t[r.store].done+1);
                    g.each_fill(r,[&](int p,int d){z.done=max(z.done,t[p].done+d);});
                    z.ret=max(t[i-1].ret,z.done);
                    if(i>g.width)z.ret=max(z.ret,t[i-g.width].ret+1);
                }
                if(a.valid){
                    branch+=i>warm;
                    bool f=policy=="both"||policy=="cost"||policy=="old"||policy=="whole";
                    bool d=policy=="both"||policy=="cost"||policy=="data"||policy=="whole";
                    int wait=policy=="cost"?3:2;
                    int left=max(t[a.left].done,t[a.threshold].done);
                    int right=max(t[a.right].done,t[a.threshold].done);
                    int early=z.done;
                    if(f&&a.lo)early=min(early,max(t[i-2].done,z.ren+2)+wait);
                    if(d&&a.ro&&(policy!="whole"||a.same))early=min(early,max(right,z.ren+2)+wait);
                    if(policy=="reverse"){
                        int compareRight=max(right,t[i-2].ren+2)+1;
                        int combine=max({left,compareRight,t[i-1].ren+2})+1;
                        early=max(combine,z.ren+2)+1;
                        if(a.ro)early=min(early,max(compareRight,z.ren+2)+2);
                    }
                    if(i>warm&&r.miss){
                        misses++;old+=a.lo;data+=a.ro;whole+=a.same;
                        int delta=z.done-early;
                        advance+=delta>0;lead+=delta;over4+=delta>4;over20+=delta>20;over100+=delta>100;
                    }
                    // Resolution only. Original compare and CCMP still feed retirement.
                    z.done=early;
                    if(policy=="reverse")z.ret=max(z.ret,z.done);
                }
                t[i]=z;
                if(name=="none"&&policy=="ref")assert(t[i].ret==g.times[i].ret&&t[i].done==g.times[i].done);
            }
            cout<<argv[2]<<','<<name<<','<<policy;
            for(int v:{n-warm,t[n].ret-t[warm].ret,cases,available,bad,revFlags,liveOut,b.launched,b.used,full,partial,branch,misses,old,data,whole,advance,lead,over4,over20,over100})cout<<','<<v;
            cout<<'\n';
        }
    }
}
