// Opportunity bounds. The events are inferred from the entire committed trace.
// No real predictor is implemented. Never report these as implementable gains.
struct Engine{
    enum Policy{RAW,FULL,ALL,PAIR,LINE,DELAY,TRIGGER,PAIRNEXT,NEXT,LINE_NEXT,DELAY_NEXT,TRIGGER_NEXT,N};
    static constexpr const char* labels[N]={"raw","base","perfect","pair","line","delay","trigger","pair_next","next","line_next","delay_next","trigger_next"};
    struct Signal{
        int primary=-1,head=-1,a=-1,b=-1,prior=-1,age=0,trigger=-1;
    };
    const Profile&p;int warm;
    std::vector<Signal> links;
    std::vector<int> next;
    Engine(const Profile&p,int warm):p(p),warm(warm),links(p.d.q.size()),next(p.d.q.size(),-1){
        std::unordered_map<U,int> pending;
        std::unordered_map<U,U> last;
        for(int i=0;i<p.d.q.size();i++){
            auto&r=p.d.q[i];auto&o=p.ops[i];
            for(auto ea:r.rd)if(ea){
                U x=ea>>6;
                auto it=pending.find(x);
                if(it!=pending.end()){
                    if(o.delay>4&&i-it->second<=512&&!r.rd[1])next[i]=it->second;
                    pending.erase(it);
                }
                if(r.rd[1])continue;
                auto jt=last.find(r.ip);
                if(jt==last.end()||jt->second!=x){
                    auto [pos,inserted]=pending.try_emplace(x+1,i);
                    if(!inserted&&pos->second+512<i)pos->second=i;
                    last[r.ip]=x;
                }
            }
            for(auto ea:r.wr)if(ea)pending.erase(ea>>6);
        }
    }
    void attach(const Repeat&w){
        int ax=-1,bx=-1,prior=-1,age=0,trigger=-1;
        for(auto&e:w.vs){
            bool oldA=ax>=0&&(p.d.q[ax].rd[0]>>6)==(e.x>>6);
            bool oldB=bx>=0&&(p.d.q[bx].rd[0]>>6)==(e.y>>6);
            if(!oldA)ax=e.a;
            if(!oldB)bx=e.b;
            Signal s{e.n,w.first,oldA&&oldB?ax:-1,oldA&&oldB?bx:-1,prior,age,trigger};
            assert(links[e.n].primary==-1);
            links[e.n]=s;
            if(trigger<0&&e.missed)trigger=e.n;
            for(int j=0;j<e.secondary;j++){
                int n=e.follower[j];assert(links[n].primary==-1);
                links[n]=s;
                if(trigger<0&&p.ops[n].miss)trigger=n;
            }
            prior=e.n;age++;
        }
    }
    void run(const char*suite,const char*name){
        std::cout<<"suite,name,model,roi,cycles,wrong,pair_wrong,line_wrong,avoided,delay,late\n";
        int regs[N][256]={};
        using Vec=std::array<int,N>;
        Vec front{},dis[320]={},clock{},ret[320]={},origin{},removed{},tooLate{},defer{};
        std::vector<Vec> out(p.d.q.size()),issue(p.d.q.size()),arrive(p.d.q.size());
        int all=0,pair=0,same=0;
        for(int n=0;n<p.d.q.size();n++){
            auto&r=p.d.q[n];auto&o=p.ops[n];auto&s=links[n];
            if(o.miss&&n>=warm){all++;pair+=s.primary>=0;same+=s.a>=0;}
            for(int j=0;j<N;j++){
                bool pf=j>=PAIRNEXT;
                int t=std::max({front[j],clock[j],n>=6?dis[(n-6)%320][j]+1:0,n>=320?ret[n%320][j]+1:0});
                clock[j]=dis[n%320][j]=t;
                int ready=std::max(t+2,o.store>=0?out[o.store][j]:0);
                for(int x:r.src)if(x&&x!=26)ready=std::max(ready,regs[j][j==RAW?x:id(x).parent]);
                issue[n][j]=ready;
                int finish=ready+o.delay;
                if(pf&&next[n]>=0)finish=std::min(finish,std::max(ready+4,issue[next[n]][j]+3+o.delay));
                if(o.merger>=0)finish=std::max(finish,out[o.merger][j]);
                out[n][j]=finish;
                for(int x:r.dst)if(x&&x!=26&&!(o.fold&&x==6))regs[j][j==RAW?x:id(x).parent]=finish;
                ret[n%320][j]=std::max({finish+1,n?ret[(n-1)%320][j]:0,n>=6?ret[(n-6)%320][j]+1:0});
                if(n==warm-1)origin[j]=ret[n%320][j];
                if(s.primary==n&&s.a>=0){
                    int start=std::max(out[s.a][j],out[s.b][j])+4;
                    if(s.trigger>=0&&(j==TRIGGER||j==TRIGGER_NEXT))start=std::max(start,out[s.trigger][j]+4);
                    if(s.prior>=0)start=std::max(start,arrive[s.prior][j]+2);
                    arrive[n][j]=start;
                }
                if(!o.miss)continue;
                bool good=j==ALL||((j==PAIR||j==PAIRNEXT)&&s.primary>=0)||((j==LINE||j==LINE_NEXT)&&s.a>=0);
                if(s.a>=0&&(j==DELAY||j==DELAY_NEXT||((j==TRIGGER||j==TRIGGER_NEXT)&&s.trigger>=0))){
                    // Earliest prediction is four cycles after both first demand completions,
                    // with two serial cycles per comparison. Require arrival by F+1 = dispatch-5.
                    good=arrive[s.primary][j]<=t-5;
                    if(n>=warm&&!good)tooLate[j]++;
                }else if((j==TRIGGER||j==TRIGGER_NEXT)&&s.a>=0&&n>=warm)defer[j]++;
                if(!good)front[j]=finish+12;else removed[j]+=n>=warm;
            }
        }
        for(int j=0;j<N;j++)std::cout<<suite<<","<<name<<","<<labels[j]<<","<<p.d.q.size()-warm<<","<<ret[(p.d.q.size()-1)%320][j]-origin[j]<<","<<all<<","<<pair<<","<<same<<","<<removed[j]<<","<<defer[j]<<","<<tooLate[j]<<"\n";
    }
};
