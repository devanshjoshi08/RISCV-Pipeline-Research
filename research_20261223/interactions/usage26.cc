// Independent replay of the cross-value component with source classification and no oracle lookups.
// At prediction only chronological memory history before n-delay is available.
#include "trace26.hh"
struct Ref {
    U pc,ea,v,path;
    int n,size,begin=-1,load=-1;
    bool write,target,stack;
    U id()const{return pc*2+write;}
};
struct PV {
    U last=0,d=0;int run=0,sr=0,inflight=0;
    void feedback(U x){
        if(run>0){sr=x-last==d?std::min(sr+1,255):1;d=x-last;}
        run=last==x?std::min(run+1,255):1;last=x;inflight--;
    }
};
struct Rel {
    U d=0,addr_d=0,last=0;
    int run=0,arun=0,changes=0,seen=0;
    void feedback(const Ref &target,const Ref &src){
        auto delta=target.v-src.v;
        auto adelta=target.ea-src.ea;
        if(run && d==delta){run=std::min(run+1,255);changes+=last!=target.v;}
        else {d=delta;run=1;changes=0;}
        arun=adelta==addr_d?std::min(arun+1,255):1;addr_d=adelta;
        last=target.v;seen++;
    }
};
U mix64(U x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
struct Score {
    U hit=0,wrong=0,equal=0,nonconst=0,samepc=0,sameea=0,nondir=0,sourcewr=0,shortstore=0,stack=0,large=0,lag100=0,nomem=0,near=0;
    void tally(const Ref&t,const Ref&a,const Rel&r,bool recent,bool mv){
        bool ok=t.v==a.v+r.d;
        hit+=ok;wrong+=!ok;
        if(!ok)return;
        equal+=!r.d;
        nonconst+=r.changes>=2;
        samepc+=a.pc==t.pc;
        sameea+=a.ea==t.ea;
        nondir+=a.pc!=t.pc && a.ea!=t.ea;
        sourcewr+=a.write;
        shortstore+=recent;
        stack+=t.stack;
        large+=t.v>=65536;
        lag100+=t.n-a.n>=100;
        nomem+=!mv;
        near+=r.arun>=32;
    }
};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):1800000,warm=argc>4?atoi(argv[4]):300000;
    int delay=argc>5?atoi(argv[5]):32,span=argc>6?atoi(argv[6]):64,cut=argc>7?atoi(argv[7]):32;
    U hist=0;
    std::vector<Ref> q;q.reserve(total/2);
    iterate26(argv[1],total,[&](const V2&v,int n){
        const auto&r=v.r;
        for(int k=0;k<6;k++){
            bool w=k>=4;
            U ea=w?r.wr[k-4]:r.rd[k];if(!ea)continue;
            int bytes=w?v.ws[k-4]:v.rs[k];U val=0;
            if(bytes<=8)memcpy(&val,w?v.wv[k-4]:v.rv[k],bytes);
            q.push_back({r.ip,ea,val,hist,n,bytes,-1,-1,w,!w&&v.scalar(),r.has(6)});
        }
        if(r.br)hist=hist*16 ^ (mix64(r.ip)&14) ^ r.tk;
    });
    std::unordered_map<U,std::unordered_map<U,Rel>> pairs;
    std::unordered_map<U,int> tagged;
    std::array<std::unordered_map<U,PV>,4> paths;
    std::unordered_map<U,int> laststore,lastval;
    auto visit=[&](const Ref&t,int mark,auto call){
        for(int i=t.begin-1;i>=0 && i>=t.begin-span;--i){
            const auto &a=q[i];
            int &stamp=tagged[a.id()];
            if(stamp==mark)continue;
            stamp=mark;
            if(a.size<=8)call(a);
        }
    };
    int at=0,mark=0;U eligible=0,base=0;
    int depth[]={0,4,12,24};
    auto key=[&](const Ref&r,int j){return mix64(r.pc)^(r.path&((1ULL<<depth[j])-1));};
    std::map<std::string,Score> s;
    for(auto key:{"all","added","varying","different","same","added_same","added_same_load","added_same_store","added_pc","added_x","added_dynamic","added_x_dynamic","added_x_dynamic_store","added_x_dynamic_load","added_x_dynamic_nonzero","added_x_dynamic_equal","added_x_dynamic_hard","added_x_dynamic_nontrivial","added_x_dynamic_noalias"})s[key];
    for(auto &t:q){
        while(at<int(q.size()) && q[at].n+delay<t.n){
            const auto &a=q[at++];
            if(a.target){
                for(int i=0;i<4;i++)paths[i][key(a,i)].feedback(a.v);
                auto &p=pairs[a.pc];visit(a,++mark,[&](const auto &b){p[b.id()].feedback(a,b);});
            }
        }
        if(t.write) laststore[t.ea]=t.n+1;
        int seen=lastval[t.v];if(t.size<=8)lastval[t.v]=t.n+1;
        if(!t.target)continue;
        t.begin=at;
        int bc=0;bool easy=false;
        for(int i=0;i<4;i++){
            auto &p=paths[i][key(t,i)];bc=std::max({bc,p.run,p.sr});
            easy|=(p.run && p.last==t.v)||(p.sr && p.last+p.d*(p.inflight+1)==t.v);
            p.inflight++;
        }
        if(t.n<warm)continue;
        eligible++;bool add=bc<cut;base+=!add;
        auto &p=pairs[t.pc];
        const Ref*choice=nullptr;const Rel*r=nullptr;
        visit(t,++mark,[&](const auto &a){
            auto it=p.find(a.id());
            if(it==p.end())return;
            const auto &cur=it->second;
            if(cur.run<cut || (r && r->run>=cur.run) || (cur.d>4096 && -cur.d>4096))return;
            choice=&a;r=&cur;
        });
        if(!r)continue;
        const auto &a=*choice;
        int old=laststore[t.ea];
        bool recent=old && t.n-old<256;
        bool mv=seen && t.n-seen<512;
        auto record=[&](const char*key,bool cond=true){if(cond)s[key].tally(t,a,*r,recent,mv);};
        bool x=t.ea!=a.ea && t.pc!=a.pc,dynamic=r->changes>=2;
        record("all");record("added",add);record("varying",dynamic);record("different",x);record("same",t.ea==a.ea);
        if(add){
            record("added_same",t.ea==a.ea);record("added_same_load",t.ea==a.ea&&!a.write);record("added_same_store",t.ea==a.ea&&a.write);
            record("added_pc",t.pc==a.pc);
            record("added_x",x);record("added_dynamic",dynamic);
            if(x && dynamic){
                record("added_x_dynamic");record("added_x_dynamic_store",a.write);record("added_x_dynamic_load",!a.write);
                record("added_x_dynamic_nonzero",r->d!=0);record("added_x_dynamic_equal",!r->d);
                record("added_x_dynamic_hard",!easy);record("added_x_dynamic_nontrivial",t.v>=65536);
                record("added_x_dynamic_noalias",!recent);
            }
        }
    }
    U nrel=0,live=0;
    for(const auto &a:pairs){nrel+=a.second.size();for(const auto &b:a.second)live+=b.second.run>=cut;}
    std::cout<<"program,roi,delay,span,cutoff,eligible,base,nrel,live,group,hit,wrong,equal,nonconst,samepc,sameea,nondir,sourcewr,shortstore,stack,large,lag100,nomem,near\n";
    for(const auto &[name,r]:s){
        std::cout<<argv[2]<<","<<total-warm<<","<<delay<<","<<span<<","<<cut<<","<<eligible<<","<<base<<","<<nrel<<","<<live<<","<<name;
        for(U x:{r.hit,r.wrong,r.equal,r.nonconst,r.samepc,r.sameea,r.nondir,r.sourcewr,r.shortstore,r.stack,r.large,r.lag100,r.nomem,r.near})std::cout<<","<<x;
        std::cout<<"\n";
    }
}
