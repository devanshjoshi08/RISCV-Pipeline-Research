// Independent, delayed, non-speculative event model for ordered projections.
// All features are computed before receiving the current label or operand EA.
struct Label{
    u64 pc=0,y=0,a=0;
};
struct Delta{
    Mode value;
    u64 ref=0;int changed=0;
    void add(u64 source,u64 dest){
        u64 off=dest-source;
        if(value.trust&&value.next==off&&source!=ref)changed=min(7,changed+1);
        if(value.trust==0)changed=0;
        value.train(off);ref=source;
    }
};
enum Model{LAST,REUSE,STEP,LOCAL,GLOBAL,PAIR,ADDRESS,RELAY,RELAYV,CODELINK,MNUM};
const char*names[MNUM]={"last_y","last_a","stride_a","local_y","prev_y","pair_y","pair_a","relay_a","vary_a","relay_y"};
constexpr int K=12;
struct Proposal{u64 g=0;int r=-1;};
struct Trial{
    u32 n;u64 pc,prior;int category;u64 base;
    array<Label,K> hist;
    Proposal opts[MNUM]{};
};
struct Feedback{Trial test;u64 y,a;};
struct Local {
    Label prior;
    u64 step=0;int conf=0,since=0;
    unordered_map<u64,Mode> next,prev;
    unordered_map<u64,Delta> byEA,byY;
    unordered_map<u64,Mode> ea,target;
    int preference[MNUM][3]{};
    unordered_set<u64>known;
};
struct Summary{
    long n=0,err=0,offer=0,saved=0,lost=0,newfix=0,fix=0,harm=0,chosennew=0,beyond=0;
};
struct Links{
    unordered_map<u64,Local>table;
    unordered_map<u64,Mode> answer;
    deque<Feedback>future;
    array<Label,K> recent{};
    Summary z[MNUM];
    void feedback(Feedback const&f){
        auto &e=f.test;u64 y=f.y,a=f.a;
        for(int j=K-1;j>0;--j)recent[j]=recent[j-1];
        recent[0]={e.pc,y,a};
        auto&s=table[e.pc];
        s.known.insert(y);
        for(int h=0;h<MNUM;h++){
            auto p=e.opts[h].g;
            if(p&&p!=e.base&&(p==y||e.base==y)){
                auto &w=s.preference[h][e.category];
                w=clamp(w+(p==y?1:-1),-7,7);
            }
        }
        if(e.prior)s.next[e.prior].train(y);
        if(e.hist[0].y)s.prev[e.hist[0].y].train(y);
        for(int j=0;j<K;++j){
            auto l=e.hist[j];
            if(!l.pc)break;
            auto key=mix(l.pc)+j;
            s.target[mix(key)^l.y].train(y);
            s.byY[key].add(l.y,y);
            if(l.a)s.ea[mix(key)^l.a].train(y);
            if(l.a&&a)s.byEA[key].add(l.a,a);
        }
        if(a)answer[a].train(y);
        if(a&&s.prior.a&&a-s.prior.a==s.step)s.conf=min(7,s.conf+1);
        else s.step=a-s.prior.a,s.conf=1;
        s.prior={e.pc,y,a};--s.since;
    }
    Trial predict(u32 n,u64 pc,u64 base,int category){
        while(!future.empty()&&future.front().test.n+64<=n){
            feedback(future.front());future.pop_front();
        }
        auto&s=table[pc];
        Trial e{n,pc,s.prior.y,category,base,recent};
        auto offer=[&](int k,u64 v,int r){
            if(v&&r>e.opts[k].r)e.opts[k]={v,r};
        };
        auto get=[&](u64 a){auto it=answer.find(a);return it==answer.end()?0:it->second.get();};
        offer(LAST,s.prior.y,1);offer(REUSE,get(s.prior.a),1);
        if(s.conf>=2)offer(STEP,get(s.prior.a+s.step*(s.since+1)),1);
        if(s.prior.y)offer(LOCAL,s.next[s.prior.y].get(),1);
        offer(GLOBAL,s.prev[recent[0].y].get(),1);
        for(int j=0;j<K;++j){
            auto l=recent[j];if(!l.pc)break;
            auto key=mix(l.pc)+j;
            auto &m=s.target[mix(key)^l.y];offer(PAIR,m.get(),m.trust);
            auto &dy=s.byY[key];
            if(dy.value.trust>=2)offer(CODELINK,l.y+dy.value.next,dy.value.trust);
            if(!l.a)continue;
            auto &e0=s.ea[mix(key)^l.a];offer(ADDRESS,e0.get(),e0.trust);
            auto &da=s.byEA[key];
            if(da.value.trust>=2){
                auto val=get(l.a+da.value.next);
                offer(RELAY,val,da.value.trust);
                if(da.changed>=1)offer(RELAYV,val,da.value.trust);
            }
        }
        s.since++;return e;
    }
    void observe(Trial const&e,u64 y,u64 a){
        future.push_back({e,y,a});
        if(e.n<500000)return;
        auto&s=table[e.pc];
        bool err=e.base!=y,fresh=!s.known.count(y);
        bool easy=false;
        for(int k=0;k<MNUM;k++){
            auto &r=z[k];r.n++;r.err+=err;
            u64 g=e.opts[k].g;
            if(!g)continue;
            r.offer++;if(g==e.base)continue;
            r.saved+=g==y;r.lost+=!err;r.newfix+=fresh&&g==y;
            if(k<=ADDRESS&&g==y)easy=true;
            if(g==y&&!easy)r.beyond++;
            if(s.preference[k][e.category]>=2){
                r.fix+=g==y;r.harm+=!err;r.chosennew+=fresh&&g==y;
            }
        }
    }
    void report(string name,int len,bool header=false){
        if(header)cout<<"trace,measured,model,n,misses,offer,saved,lost,newfix,fix,harm,chosennew,exclusive_raw\n";
        else for(int k=0;k<MNUM;k++){
            auto&r=z[k];
            cout<<name<<','<<len<<','<<names[k]<<','<<r.n<<','<<r.err<<','<<r.offer<<','<<r.saved<<','<<r.lost<<','<<r.newfix<<','<<r.fix<<','<<r.harm<<','<<r.chosennew<<','<<r.beyond<<'\n';
        }
    }
};
