#include "champ.hh"
#include "cbp2016_tage_sc_l.h"
// Structural probe. The current branch's latest two load addresses and intervening writes are oracles.
constexpr int NMODES=19;
static const char *names[]={"single","pair","single_version","pair_version","role","role_version","order","order_version","global","global_version","invert","random","bias","writer","reader","writeage","readage","access","pairaccess"};
struct Access{U writer=0,reader=0;int written=0,read=0;};
struct Meta{U a=0,v=0; int n=-10000; U writer=0,reader=0;int wa=0,ra=0;};
inline int age(int n,int t){return t?1+31-__builtin_clz(unsigned(n+1-t)):0;}
struct Origins{
    Meta x,y;
    void push(const Meta&m){
        if(!m.a || m.n==x.n || m.n==y.n) return;
        if(m.n>x.n){ y=x;x=m; }
        else if(m.n>y.n) y=m;
    }
    void merge(const Origins&o){push(o.x);push(o.y);}
};
inline U h(U x) {
    x ^= x>>30; x*=0xbf58476d1ce4e5b9ULL; x^=x>>27; x*=0x94d049bb133111ebULL; return x^(x>>31);
}
inline int sat(int v,int bits){return std::max(-(1<<bits)+1,std::min((1<<bits)-1,v));}
struct Picker {
    int counter[2][2]{};
    bool choose(bool weak,bool dir){return counter[weak][dir]>=3;}
    void train(bool weak,bool dir,bool correct){
        auto &g=counter[weak][dir]; g=std::max(-12,std::min(15,g+(correct?1:-1)));
    }
};
struct Stat{
    U proposed=0,fix=0,harm=0,fix_gate=0,harm_gate=0,fix_new=0,harm_new=0,fix_weak=0,harm_weak=0;
    void propose(Picker &gate, bool roi,bool weak,bool base,int signal,bool actual,bool fresh){
        if(!signal || (signal>0)==base) return;
        bool dir=signal>0,right=dir==actual;
        bool act=gate.choose(weak,dir);
        if(roi){
            proposed++;
            if(right)fix++;else harm++;
            if(act){
                if(right) fix_gate++; else harm_gate++;
                if(fresh){ if(right) fix_new++; else harm_new++; }
                if(weak){ if(right) fix_weak++; else harm_weak++; }
            }
        }
        gate.train(weak,dir,right);
    }
};
struct Models{
    std::array<std::unordered_map<U,int8_t>,NMODES> mem;
    std::array<Stat,NMODES> stats;
    std::unordered_map<U,std::array<Picker,NMODES>> gates;
    U n=0,two=0,err=0,err1=0,err2=0,err_new=0,err_two_old=0;
    void test(int t, U pc, bool roi, bool weak, bool base, bool actual, const Origins &o){
        bool miss=base!=actual;
        if(roi){ n++; err+=miss; }
        if(t-o.x.n>128)return;
        if(roi)err1+=miss;
        bool both=t-o.y.n<=128 && o.y.a!=o.x.a;
        if(roi && both) {two++;err2+=miss;}
        auto &gate=gates[pc];
        U k=h(pc);
        int label=actual?1:-1;
        U ax=h(o.x.a),ay=h(o.y.a);
        U vx=h(ax^o.x.v),vy=h(ay^o.y.v);
        U x[2]={ax,vx},y[2]={ay,vy};
        U key[4]={k^ax,k^h(ax)^ay,k^vx,k^h(vx)^vy};
        bool fresh=both && !mem[1].count(key[1]);
        if(roi && fresh)err_new+=miss;
        for(int z=0;z<4;z++)if(!(z&1)||both){
            auto &value=mem[z][key[z]];
            stats[z].propose(gate[z],roi,weak,base,value,actual,fresh);
            value=sat(value+label,2);
        }
        stats[10].propose(gate[10],roi,weak,base,base?-1:1,actual,fresh);
        stats[11].propose(gate[11],roi,weak,base,(h(t)&1)?1:-1,actual,fresh);
        auto mk=[](const Meta &x){return h(x.writer)^h(x.reader+1)^h(x.wa*64+x.ra);};
        U ext[]={k,k^h(o.x.writer),k^h(o.x.reader),k^h(o.x.wa),k^h(o.x.ra),k^mk(o.x),k^h(mk(o.x))^mk(o.y)};
        for(int z=12;z<NMODES;z++)if(z!=18||both){
            auto &value=mem[z][ext[z-12]];
            stats[z].propose(gate[z],roi,weak,base,value,actual,fresh);
            value=sat(value+label,2);
        }
        if(!both)return;
        for(int version=0;version<=1;version++){
            U a=x[version],b=y[version];
            for(int m=4+version;m<10;m+=2){
                U ia,ib;
                if(m<6){ ia=k^a; ib=k^b^0xb03ef045cb48f2bdULL; }
                else if(m<8){ ia=k^a;ib=k^b; }
                else { ia=a;ib=b; }
                auto &table=mem[m]; bool known=table.count(ia)&&table.count(ib);
                auto &sa=table[ia];auto &sb=table[ib];
                if(roi && m==4 && known && fresh)err_two_old+=miss;
                int delta=sa-sb;
                int proposal=std::abs(delta)>=3?delta:0;
                stats[m].propose(gate[m],roi,weak,base,proposal,actual,fresh);
                if(delta*label<=4){
                    sa=sat(sa+label,4);
                    sb=sat(sb-label,4);
                }
            }
        }
    }
};
int main(int argc,char**argv){
    assert(argc>=3);
    int total=argc>3?atoi(argv[3]):3000000,warm=argc>4?atoi(argv[4]):500000;
    auto trace=read_records(argv[1],total);
    auto &bp=cbp2016_tage_sc_l;bp.setup();
    std::unordered_map<U,Access> versions;
    std::array<Origins,256> regs{};
    Models models;
    for(int n=0;n<total;n++){
        auto &r=trace[n];
        Origins dep{};
        for(auto s:r.src) if(s && s!=26)dep.merge(regs[s]);
        for(auto a:r.rd)if(a){
            // Ordinary load values start a new provenance. Read-modify-flags instructions may also consume register data.
            if(!r.has(25,true))dep={};
            auto &m=versions[a>>3];
            dep.push({a,U(m.written),n,m.writer,m.reader,age(n,m.written),age(n,m.read)});
            m.reader=r.ip; m.read=n+1;
        }
        for(auto a:r.wr)if(a){ auto &m=versions[a>>3];m.written=n+1;m.writer=r.ip; }
        for(auto d:r.dst)if(d&&d!=26)regs[d]=dep;
        if(!r.br)continue;
        U pc=r.ip,next=n+1<total?trace[n+1].ip:r.ip+1;
        int type=r.brtype();
        if(type!=1){bp.TrackOtherInst(pc,type,r.tk,r.tk,next);continue;}
        bool pred=bp.predict(n,0,pc);
        bool weak=std::abs(LSUM)<bp.THRES || bp.LowConf;
        models.test(n,pc,n>=warm,weak,pred,r.tk,dep);
        bp.history_update(n,0,pc,1,pred,r.tk,next);
        bp.update(n,0,pc,r.tk,pred,next);
    }
    std::cout<<"program,mode,instructions,conditional,paired,errors,single_errors,paired_errors,fresh_errors,fresh_both_known,changes,fix,harm,gated_fix,gated_harm,fresh_fix,fresh_harm,weak_fix,weak_harm,entries\n";
    for(int m=0;m<NMODES;m++){
        std::cout<<argv[2]<<","<<names[m]<<","<<total-warm;
        auto &s=models.stats[m];
        for(U v:{models.n,models.two,models.err,models.err1,models.err2,models.err_new,models.err_two_old,s.proposed,s.fix,s.harm,s.fix_gate,s.harm_gate,s.fix_new,s.harm_new,s.fix_weak,s.harm_weak})std::cout<<","<<v;
        std::cout<<","<<models.mem[m].size()<<"\n";
    }
}
