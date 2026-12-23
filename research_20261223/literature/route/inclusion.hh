// Permanent absence from DTLB/ITLB implies no intervening references to the target page here.
// Without synonyms, prefetches or coherence refill, evicted victim representatives never revive.
struct Inclusion {
    struct State{u64 mask=0,first=0,last=0;};
    struct Victim{u64 key,select;};
    struct Counters{long nc=0,any=0,hit=0,rep=0,present=0,same=0;};
    static constexpr int caps[]={8,11,12,16,22,24,32,44,48,64,88,96,128};
    static constexpr int choices=sizeof(caps)/sizeof(*caps);
    static constexpr const char* labels[]={"full","first","last","any"};
    unordered_map<u64,State> pages;
    vector<Victim> directory[4];
    Counters stats[2][2][4][choices]{};
    Set tlb[16];
    Set ic[64];
    void step(u64 ip,bool late,bool roi){
        u64 ln=ip>>6,pg=ip>>12,b=ln&63,mask=1ULL<<b;
        auto &st=pages[pg];
        auto &bucket=tlb[pg&15];
        u64 out=bucket.slot[3];
        if(!bucket.lookup(pg,4)){
            auto&z=stats[ip>>63][late];
            for(int j=0;j<4;++j){
                auto &q=directory[j];
                int rank=INT_MAX;bool same=false;
                int n=0;
                for(auto e:q){
                    if(j&&!(e.select&pages.at(e.key).mask))continue;
                    if(e.key==pg){rank=n;same=(e.select&mask&st.mask)!=0;continue;}
                    q[n++]=e;
                }
                q.resize(n);
                if(roi)for(int k=0;k<choices;++k){
                    auto&c=z[j][k];c.nc++;
                    c.any+=st.mask!=0;c.hit+=(st.mask&mask)!=0;
                    c.rep+=rank<caps[k];c.present+=rank<caps[k]&&bool(st.mask&mask);
                    c.same+=rank<caps[k]&&same;
                }
                if(out!=absent){
                    auto &o=pages.at(out);
                    auto selected=j==1?o.first:j==2?o.last:j==3?o.mask:0;
                    if(!j||(selected&o.mask)){
                        q.insert(q.begin(),{out,selected});
                        if(q.size()>128)q.resize(128);
                    }
                }
            }
            st.first=mask;
        }
        st.last=mask;
        auto &set=ic[b];
        u64 victim=set.slot[7];
        if(!set.lookup(ln,8)){
            if(victim!=absent)pages.at(victim>>6).mask&=~mask;
            st.mask|=mask;
        }
    }
    void dump(const char*name,int roi)const{
        for(int h=0;h<2;++h)for(int l=0;l<2;++l)for(int j=0;j<4;++j)for(int k=0;k<choices;++k){
            auto&c=stats[h][l][j][k];
            cout<<name<<','<<roi<<','<<h<<','<<l<<','<<labels[j]<<','<<caps[k];
            for(long x:{c.nc,c.any,c.hit,c.rep,c.present,c.same})cout<<','<<x;
            cout<<'\n';
        }
    }
};
