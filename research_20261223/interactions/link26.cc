#include "link26.hh"
using namespace links;
struct Score {
    U hits=0,err=0,extra=0,ebad=0,same=0,equal=0,distinct=0,nonzero=0,store=0,cold=0,novel=0,novelbad=0,novelx=0,noveld=0,novelmiss=0,unrar=0,unrarbad=0,nopos=0,noposbad=0;
};
constexpr int cuts[]={8,16,32,64,96};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int delay=argc>5?atoi(argv[5]):32,nt=argc>6?atoi(argv[6]):1024,ns=argc>7?atoi(argv[7]):256,nv=argc>8?atoi(argv[8]):256,slots=argc>9?atoi(argv[9]):MAX;
    assert(delay>=0&&slots>=1&&slots<=MAX&&std::has_single_bit(unsigned(nt))&&std::has_single_bit(unsigned(ns))&&std::has_single_bit(unsigned(nv)));
    U path=0;Cache<64,8> l1;
    std::vector<Ref> q;q.reserve(total/2);
    iterate26(argv[1],total,[&](const V2&v,int n){
        const auto&r=v.r;
        for(int k=0;k<6;k++){
            bool w=k>=4;
            U ea=w?r.wr[k-4]:r.rd[k];if(!ea)continue;
            int bytes=w?v.ws[k-4]:v.rs[k];U val=0;
            if(bytes<=8)memcpy(&val,w?v.wv[k-4]:v.rv[k],bytes);
            q.push_back({r.ip,ea,val,path,n,bytes,-1,hash(r.ip*2+w),hash(r.ip),w,!w&&v.scalar(),!l1.access(ea>>6),r.has(6)});
        }
        if(r.br)path=path*16 ^ (mix(r.ip)&14) ^ r.tk;
    });
    Strong strong;
    Bank obs(q,ns,0,false),val(q,ns,nv,true);
    std::vector<Table> tab;
    for(int j=0;j<COUNT;j++)tab.emplace_back(Mode(j),nt,slots);
    Score scores[COUNT+1][std::size(cuts)];U eligible=0;
    std::unordered_map<U,int> stores;
    for(auto &t:q){
        while(obs.at<int(q.size()) && q[obs.at].n+delay<t.n){
            auto &a=q[obs.at];
            if(a.target){
                while(val.at<a.begin)val.add();
                assert(val.at==a.begin);
                strong.feedback(a);
                auto it=stores.find(a.ea);
                bool recent=it!=stores.end()&&a.n-it->second<=256;
                for(auto &table:tab)table.feedback(val,a,recent);
            }
            if(a.write)stores[a.ea]=a.n;
            obs.add();
        }
        if(!t.target)continue;
        t.begin=obs.at;
        Out pred[COUNT+1];pred[COUNT]=strong.predict(t);
        if(t.n<warm)continue;
        eligible++;
        for(int j=0;j<COUNT;j++)pred[j]=tab[j].predict(obs,t);
        for(int z=0;z<std::size(cuts);z++){
            int cut=cuts[z];
            for(int j=0;j<=COUNT;j++){
                auto &p=pred[j];if(p.run<cut)continue;
                auto &s=scores[j][z];
                bool hit=p.value==t.v;
                s.hits+=hit;s.err+=!hit;
                if(j==COUNT||pred[COUNT].run>=cut)continue;
                s.extra+=hit;s.ebad+=!hit;
                const auto &a=q[p.index];
                bool distinct=t.ea!=a.ea&&t.pc!=a.pc;
                if(hit){s.same+=a.ea==t.ea;s.equal+=!p.delta;s.distinct+=distinct;s.nonzero+=distinct&&p.delta;s.store+=a.write;s.cold+=t.miss;}
                if(pred[RAR].run<cut){s.unrar+=hit;s.unrarbad+=!hit;}
                if(pred[POS].run<cut){s.nopos+=hit;s.noposbad+=!hit;}
                if(pred[RAR].run<cut&&pred[EQ].run<cut&&pred[POS].run<cut){
                    s.novel+=hit;s.novelbad+=!hit;s.novelx+=hit&&distinct;s.noveld+=hit&&distinct&&p.delta;s.novelmiss+=hit&&t.miss;
                }
            }
        }
    }
    std::cout<<"program,roi,delay,targets,sources,reverse,slots,eligible,mode,cut,hit,err,extra,ebad,same,equal,distinct,nonzero,store,cold,novel,novelbad,novelx,noveld,novelmiss,unrar,unrarbad,nopos,noposbad\n";
    for(int j=0;j<=COUNT;j++)for(int z=0;z<std::size(cuts);z++){
        auto &s=scores[j][z];
        std::cout<<argv[2]<<","<<total-warm<<","<<delay<<","<<nt<<","<<ns<<","<<nv<<","<<slots<<","<<eligible<<","<<(j==COUNT?"base":labels[j])<<","<<cuts[z];
        for(U x:{s.hits,s.err,s.extra,s.ebad,s.same,s.equal,s.distinct,s.nonzero,s.store,s.cold,s.novel,s.novelbad,s.novelx,s.noveld,s.novelmiss,s.unrar,s.unrarbad,s.nopos,s.noposbad})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
