#include "issue26.hh"
using namespace issue;
constexpr int DEP=64;
enum Source {LOCAL,PVAL,PEA,CVAL,CEA,ANCESTOR,NONANC,REPEAT,NADDR};
const char* names[]={"local","pos_v","pos_a","pc_v","pc_a","ancestor","other_v","other_a"};
struct Choice {
    int n=-3;
    uint8_t score=0;
    bool value=false,ok=false,ancestor=false,store=false,different=false,dynamic=false;
    void offer(int c,const Ref&a,bool val,bool good,bool anc,const Ref&t,bool varies,bool older=false){
        if(c<score||(c==score&&(!older||n<=a.n)))return;
        n=a.n;score=c;value=val;ok=good;ancestor=anc;store=a.write;
        different=a.ea!=t.ea&&a.pc!=t.pc;dynamic=varies;
    }
    int eta(const State&u,const std::vector<State>&t)const{
        if(!score||!ok)return INT_MAX;
        if(n<0)return u.d+2;
        return std::max(u.d+2,(value?t[n].r:t[n].addr)+1);
    }
};
struct Item {Choice p[NADDR];};
struct Count {
    int d=0,run=0,changes=0;
    void update(U r,bool changed){
        if(r>4096 && -r>4096){run=0;changes=0;return;}
        if(!run||U(d)!=r){d=int(r);run=1;changes=0;}
        else{run=std::min(255,run+1);changes+=changed;}
    }
};
struct Cell {
    U last=0;Count val,ea;
    void update(const Ref&t,const Ref&a){
        if(a.valid())val.update(t.ea-a.v,t.ea!=last);
        else val.run=0;
        ea.update(t.ea-a.ea,t.ea!=last);
        last=t.ea;
    }
};
struct Bucket {
    Cell mem[DEP],loads[DEP];
    std::unordered_map<U,Cell> pc;
};
struct Report {
    U proposals=0,good=0,bad=0,earlier=0,earlier_hit=0,earlier_miss=0,saved=0,anc=0,other=0,store=0,dyn=0,stack=0,distinct=0;
    void record(const Choice&c,const Ref&t,int gain){
        proposals++;good+=c.ok;bad+=!c.ok;
        if(gain<=0||!c.ok)return;
        earlier++;earlier_hit+=!t.miss;earlier_miss+=t.miss;saved+=gain;anc+=c.ancestor;other+=!c.ancestor;
        store+=c.store;dyn+=c.dynamic;stack+=t.stack;distinct+=c.different;
    }
};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int lag=argc>5?atoi(argv[5]):32,cut=argc>6?atoi(argv[6]):16;
    int w=argc>7?atoi(argv[7]):6,rob=argc>8?atoi(argv[8]):320,miss=argc>9?atoi(argv[9]):120,penalty=argc>10?atoi(argv[10]):12;
    bool strict=argc>11?atoi(argv[11]):true,fold=argc>12?atoi(argv[12]):true;
    int choose=argc>13?atoi(argv[13]):0;
    Capture h(argv[1],total,w,rob,miss,penalty,fold);
    Graph g(h,warm);
    int refCycles=g.run([](int,const State&,const auto&){return INT_MAX;},strict);
    auto &q=h.q;
    std::vector<Item> items(h.targets.size());
    std::unordered_map<U,Bucket> tables;
    Strong local;
    std::vector<int> loads,nload;
    for(int j=0;j<q.size();j++){nload.push_back(loads.size());if(!q[j].write)loads.push_back(j);}
    std::vector<int> mark(total,-1);
    std::vector<int> todo;todo.reserve(256);
    std::unordered_map<U,int> stamps;
    int stamp=0;
    auto each=[&](int idx,bool update,int target){
        const auto&t=q[idx];auto &b=tables[t.pc];
        if(!update){
            todo={t.n};
            int oldest=q[std::max(0,idx-DEP)].n;
            for(int j=0;j<todo.size();j++)for(int x:h.ops[todo[j]].src)if(x>=oldest&&mark[x]!=t.n){
                todo.push_back(x);mark[x]=t.n;
            }
        }
        ++stamp;
        auto use=[&](Cell&c,const Ref&a,int where){
            if(update){c.update(t,a);return;}
            bool parent=mark[a.n]==t.n;
            auto vote=[&](int type,bool val,const Count&s){
                if(s.run<cut)return;
                Choice z;
                z.offer(s.run,a,val,(val?a.v:a.ea)+U(s.d)==t.ea,parent,t,s.changes>=2);
                auto &p=items[target].p[type];
                if(!p.score){p=z;return;}
                bool prefer=z.score>p.score;
                if(choose==1)prefer=prefer||(z.score==p.score&&z.n<p.n);
                if(choose==2)prefer=z.n<p.n;
                if(choose==3||choose==4){
                    int early=g.t[t.n].d+2;
                    auto age=[&](const Choice&r){
                        int eta=std::max(early,(r.value?g.t[r.n].r:g.t[r.n].addr)+1);
                        return choose==3?eta:int(eta>early);
                    };
                    prefer=age(z)<age(p)||(age(z)==age(p)&&prefer);
                }
                if(prefer)p=z;
            };
            if(a.valid())vote(where,true,c.val);
            vote(where+1,false,c.ea);
        };
        for(int j=idx-1;j>=0&&j>=idx-DEP;j--){
            const auto&a=q[j];U key=a.pc*2+a.write;
            use(b.mem[idx-1-j],a,PVAL);
            if(stamps[key]!=stamp){stamps[key]=stamp;use(b.pc[key],a,CVAL);}
            if(update)continue;
            bool parent=mark[a.n]==t.n;
            auto &p=items[target].p;
            auto earliest=[&](int type,bool val){
                auto &u=g.t[t.n];auto &s=g.t[a.n];
                int eta=std::max(u.d+2,(val?s.r:s.addr)+1);
                if(eta<p[type].eta(u,g.t))p[type].offer(1,a,val,true,parent,t,false,true);
            };
            auto near=[](U d){return d<=4096||0-d<=4096;};
            if(a.valid()&&near(t.ea-a.v))earliest(parent?ANCESTOR:NONANC,true);
            if(!parent&&near(t.ea-a.ea))earliest(REPEAT,false);
        }
        int end=nload[idx];
        for(int j=end-1;j>=0&&j>=end-DEP;j--)use(b.loads[end-1-j],q[loads[j]],PVAL);
    };
    int commit=0;
    U eligible=0,cond=0,misp=0;
    for(int n=warm;n<total;n++){cond+=h.ops[n].cond;misp+=h.ops[n].miss;}
    for(int k=0;k<h.targets.size();k++){
        int i=h.targets[k];auto t=q[i];t.v=t.ea;
        while(q[h.targets[commit]].n+lag<t.n){
            int j=h.targets[commit++];
            auto a=q[j];a.v=a.ea;
            local.feedback(a);each(j,true,-1);
        }
        Out v=local.predict(t);
        if(v.run>=cut)items[k].p[LOCAL]={-1,uint8_t(v.run),false,v.value==t.ea};
        if(t.n>=warm)eligible++;
        each(i,false,k);
    }
    std::cout<<"program,roi,lag,cut,width,rob,miss,penalty,strict,fold,eligible,cond,misp,policy,refcycles,cycles,proposals,good,bad,earlier,earlier_hit,earlier_miss,saved,anc,other,store,dyn,stack,distinct\n";
    const int loc=1<<LOCAL,pos=(1<<PVAL)|(1<<PEA),pcs=(1<<CVAL)|(1<<CEA),basis=loc|pos;
    std::vector<std::pair<std::string,int>> policies;
    for(int j=0;j<NADDR;j++)policies.emplace_back(names[j],1<<j);
    policies.emplace_back("basis",basis);policies.emplace_back("basis_v",basis|(1<<CVAL));policies.emplace_back("basis_a",basis|(1<<CEA));
    policies.emplace_back("all",basis|pcs);policies.emplace_back("all_anc",basis|pcs|(1<<ANCESTOR));
    policies.emplace_back("all_other_v",basis|pcs|(1<<ANCESTOR)|(1<<NONANC));
    policies.emplace_back("all_other_a",basis|pcs|(1<<ANCESTOR)|(1<<REPEAT));
    policies.emplace_back("all_near",(1<<NADDR)-1);policies.emplace_back("ideal",-1);
    for(auto &[name,bits]:policies){
        Report stat;
        auto select=[&](int k,const State&u,const auto&t){
            const auto &r=q[h.targets[k]];auto &p=items[k].p;
            if(bits==-1)return u.d+2;
            int best=INT_MAX,which=-1;
            for(int j=0;j<NADDR;j++){
                if(!(bits&(1<<j))||!p[j].score)continue;
                int eta=p[j].eta(u,t);
                if(eta<best||which<0){best=eta;which=j;}
            }
            if(which>=0&&r.n>=warm){
                int natural=std::max(u.raw,u.addr);
                int gain=natural-std::max(u.raw,std::min(natural,best));
                stat.record(p[which],r,gain);
            }
            return best;
        };
        int cycles=g.run(select,strict);
        std::cout<<argv[2]<<","<<total-warm<<","<<lag<<","<<cut<<","<<w<<","<<rob<<","<<miss<<","<<penalty<<","<<strict<<","<<fold<<","<<eligible<<","<<cond<<","<<misp<<","<<name<<","<<refCycles<<","<<cycles;
        for(U x:{stat.proposals,stat.good,stat.bad,stat.earlier,stat.earlier_hit,stat.earlier_miss,stat.saved,stat.anc,stat.other,stat.store,stat.dyn,stat.stack,stat.distinct})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
