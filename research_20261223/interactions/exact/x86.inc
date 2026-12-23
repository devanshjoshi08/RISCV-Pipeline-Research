Batch collect(int argc,char**argv){
    assert(argc>=4);int n=argc>=5?atoi(argv[4]):1000000,warm=argc>=6?atoi(argv[5]):150000;
    Data data(argv[1],n);Profile p(data,true);
    struct Slot{u32 dispatch=0,out=0,ret=0;Feeder tag;};
    vector<Slot> t(n);vector<Event> events;
    int reg[256][8];memset(reg,255,sizeof(reg));
    u32 front=0,now=0;
    u64 hist=0,miss=0,cost=0;
    for(int i=0;i<n;i++){
        auto&r=data.q[i];auto&o=p.ops[i];auto&u=t[i];
        u.dispatch=now=max({front,now,i>=6?t[i-6].dispatch+1:0u,i>=320?t[i-320].ret+1:0u});
        u32 ready=max(now+8,o.store>=0?t[o.store].out:0u);
        for(auto x:r.src)if(x&&x!=26){
            auto a=pin_alias::id(x);
            for(int j=0;j<8;j++)if(a.reads&(1<<j)){
                int k=reg[a.parent][j];if(k<0)continue;
                auto&y=t[k];ready=max(ready,y.out);
                if(y.tag.id>u.tag.id&&i+1-y.tag.id<=128&&y.tag.depth<8)u.tag=y.tag;
            }
        }
        if(u.tag.id)u.tag.depth++;
        u.out=ready+o.delay;if(o.merger>=0)u.out=max(u.out,t[o.merger].out);
        u.ret=max({u.out+1,i?t[i-1].ret:0u,i>=6?t[i-6].ret+1:0u});
        if(o.cond){
            bool roi=i>=warm;
            if(o.miss){front=u.out+6;if(roi){miss++;cost+=front-now;}}
            if(u.tag.id){
                assert(u.tag.done<=u.out);
                events.push_back({r.ip,hist,u.tag,now,u.out,u32(i+1),o.miss,bool(r.tk^o.miss),roi,u.ret});
            }
            hist=(hist<<1)|r.tk;
        }
        if(o.load)u.tag=!r.rd[1]?Feeder{r.ip,r.rd[0],u32(i+1),ready,u.out,0}:Feeder{};
        if(r.br)u.tag={};
        for(auto x:r.dst)if(x&&x!=26&&!(o.fold&&x==6)){
            auto a=pin_alias::id(x);
            for(int j=0;j<8;j++)if(a.writes&(1<<j))reg[a.parent][j]=i;
        }
    }
    setenv("ROI_CYCLES",to_string(t.back().ret-t[warm-1].ret).c_str(),1);
    return {std::move(events),miss,cost};
}
