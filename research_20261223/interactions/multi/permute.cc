#include "../../branches/refbp.h"
#include "../../frontier/trace.hh"
#include <numeric>
// A fixed, data-derived lane mapping is a diagnostic for possible permutations.
// The raw format omits opcodes, preventing direct instruction identification.
constexpr int warm=800000;
enum Action {UNCHANGED,MOVE,DUP,UNARY,WIDE,TWO,ALL};
struct Layout{
    Action k=UNCHANGED;
    int grain=0,sources=0;
    array<unsigned char,16> lane{};
    bool match(const Val *src,Val out)const{
        auto d=(const unsigned char*)&out,a=(const unsigned char*)src;
        for(int i=0;i<16;i++)if(d[i]!=a[lane[i]])return false;
        return true;
    }
};
struct Hyp{
    U valid[16];
    Hyp(){fill_n(valid,16,~U(0));}
    bool possible=true;
    void train(int g,int m,const Val *src,Val out){
        if(!possible)return;
        auto d=(const unsigned char*)&out,a=(const unsigned char*)src;
        for(int i=0;i<16/g;i++){
            U candidate=valid[i]&((U(1)<<(16*m/g))-1);
            while(candidate){
                int j=countr_zero(candidate);candidate&=candidate-1;
                if(memcmp(d+i*g,a+j*g,g))valid[i]&=~(U(1)<<j);
            }
            valid[i]&=(U(1)<<(16*m/g))-1;
            if(!valid[i]){possible=false;return;}
        }
    }
};
struct PC{
    int n=0,m=0,changes=0,moves=7,passed=0,failed=0;
    Val last{};
    bool high=false,reject=false,frozen=false;
    Hyp mappings[4];
    Layout l;
    void learn(int count,const Val *in,Val out){
        if(m&&m!=count)reject=true;
        if(reject)return;
        m=count;changes+=n&&!(last==out);n++;high|=out.hi!=0;last=out;
        for(int i=0;i<3;i++)if(i>=m||!(in[i]==out))moves&=~(1<<i);
        for(int i=3;i>=0;--i)mappings[i].train(1<<i,m,in,out);
    }
    void freeze(){
        frozen=true;
        if(n<16||changes<4||!high||reject)return;
        if(moves){
            int j=countr_zero(unsigned(moves));l.k=MOVE;l.grain=16;l.sources=1<<j;
            iota(l.lane.begin(),l.lane.end(),16*j);return;
        }
        for(int g=3;g>=0;--g){
            auto&h=mappings[g];if(!h.possible)continue;
            int size=1<<g;
            bool unique=true;U selected=0;
            for(int i=0;i<16/size;i++){
                unique&=popcount(h.valid[i])==1;selected|=h.valid[i];
            }
            if(!unique)continue;
            l.grain=size;
            for(int i=0;i<16;i++){
                int j=countr_zero(h.valid[i/size]);
                int index=j*size+(i%size);
                l.lane[i]=index;l.sources|=1<<(index/16);
            }
            l.k=popcount(selected)==1?DUP:popcount(unsigned(l.sources))==1?UNARY:size>=8?WIDE:TWO;
            return;
        }
    }
};
static const int vports=getenv("VPORTS")?atoi(getenv("VPORTS")):0;
static const int sports=getenv("SPORTS")?atoi(getenv("SPORTS")):vports;
static const bool fuse=getenv("FUSE")&&atoi(getenv("FUSE"));
struct Clock{
    struct Use{int t=-1;unsigned char vector=0,shuffle=0;};
    array<Use,4096> issueSlots{};
    int prevResult=0;
    int issue(int now,int t,bool shuffle){
        if(!vports)return t;
        for(;;t++){
            auto&p=issueSlots[t%issueSlots.size()];
            if(p.t!=t){
                assert(p.t<now&&t-now<4096);
                p={t,0,0};
            }
            if(p.vector<vports&&(!shuffle||p.shuffle<sports)){
                p.vector++;p.shuffle+=shuffle;
                return t;
            }
        }
    }
    static constexpr int rob=384,width=6;
    int rf[Regs]{},ren[rob]{},ret[rob]{},lastRen=0,lastRet=0,resume=0,base=0;
    void step(int i,const Rec&r,int baseReg,bool miss,bool combined,const Layout&l,int maxAction,int shuffleLatency){
        int t=max(lastRen,resume);
        if(i>=width)t=max(t,ren[(i-width)%rob]+1);
        if(i>=rob)t=max(t,ret[i%rob]+1);
        int in=t+2,tag=t;
        for(int j=0;j<r.nin;j++){
            in=max(in,rf[r.in[j]]);
            if(j<3&&(l.sources&(1<<j)))tag=max(tag,rf[r.in[j]]);
        }
        int latency=r.kind==1?4:r.kind==6||r.kind==7?3:1;
        if(l.k!=UNCHANGED)latency=min(latency,shuffleLatency);
        int done=in+latency;
        if(l.k!=UNCHANGED&&int(l.k)<=maxAction)done=tag;
        else if(fuse&&combined)done=max(t,prevResult);
        else if((r.kind==0||r.kind==6||r.kind==7)&&r.nout==1&&r.out[0]>=32&&r.out[0]<64)done=issue(t,in,l.k!=UNCHANGED)+latency;
        prevResult=done;

        int baseDone=baseReg>=0?max(t+2,rf[baseReg])+1:0;
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65)rf[r.out[j]]=r.out[j]==baseReg?baseDone:done;
        int retirement=max({lastRet,done,baseDone});
        if(i>=width)retirement=max(retirement,ret[(i-width)%rob]+1);
        resume=miss?done+10:0;
        ren[i%rob]=lastRen=t;ret[i%rob]=lastRet=retirement;
        if(i==warm-1)base=lastRet;
    }
};
int main(int argc,char**argv){
    assert(argc>=4);int n=atoi(argv[3]);assert(n>warm);
    unordered_map<U,PC> profile;
    Val value[Regs]{};bool seen[Regs]{};
    Clock clocks[2][ALL];
    assert(vports>=0&&sports<=vports&&(!vports||sports>0));
    int lastA=-1,lastB=-1,lastD=-1;
    uint32_t prevMask=0;int combinations=0;bool available=false;
    Reference bp(64);
    Source input(argv[1]);Rec r;
    static_assert(sizeof(Val)==16);
    U vec=0,any=0,present=0,bad=0,misses=0,ambiguousStore=0,flagStore=0;
    U actions[ALL]{},bygrain[17]{};
    for(int i=0;i<n;++i){
        assert(input.read(r));
        int baseReg=-1;
        if(r.upd){
            for(int k=0;k<r.nout;k++)for(int j=0;j<r.nin;j++)
                if(r.out[k]<32&&r.out[k]==r.in[j]){assert(baseReg<0||baseReg==r.out[k]);baseReg=r.out[k];}
            if(baseReg<0){
                assert(r.kind==2&&r.nout==1);
                ambiguousStore++;flagStore+=r.v[0].lo<=1;
            }
        }
        bool miss=false;
        if(r.br()){
            static constexpr Type types[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
            Macro m;m.type=types[r.kind];m.pc=r.pc;m.target=r.target;m.taken=r.taken;
            auto p=bp.at(m,i);
            miss=m.type==COND&&p.pred!=m.taken;misses+=miss&&i>=warm;
        }
        Layout l;
        if((r.kind==0||r.kind==6||r.kind==7)&&r.nout==1&&r.out[0]>=32&&r.out[0]<64){
            vec+=i>=warm;
            Val in[3]{};bool ok=r.nin>=1&&r.nin<=3;
            for(int j=0;j<r.nin&&ok;j++){
                int x=r.in[j];ok=x>=32&&x<64&&seen[x];in[j]=value[x];
            }
            if(ok){
                auto&p=profile[r.pc];
                if(i<warm)p.learn(r.nin,in,r.v[0]);
                else{
                    any++;
                    if(!p.frozen)p.freeze();
                    if(p.l.k!=UNCHANGED){
                        present++;
                        if(p.m==r.nin&&p.l.match(in,r.v[0])){
                            l=p.l;actions[l.k]++;bygrain[l.grain]++;p.passed++;
                        }else{bad++;p.failed++;}
                    }
                }
            }
        }
        bool combined=false;
        if((l.k==TWO||l.k==WIDE)&&r.nin==2){
            uint32_t mask=0;
            for(auto j:l.lane){assert(j<32);mask|=uint32_t(1)<<j;}
            int a=r.in[0],b=r.in[1];
            if(available&&a==lastA&&b==lastB&&lastD!=a&&lastD!=b&&(mask^prevMask)==~uint32_t(0))combined=true;
            lastA=a;lastB=b;lastD=r.out[0];prevMask=mask;
            available=!combined;
        }else available=false;
        combinations+=combined;
        for(int j=0;j<r.nout;j++){seen[r.out[j]]=true;value[r.out[j]]=r.v[j];}
        for(int sl=0;sl<2;sl++)for(int k=0;k<ALL;k++)clocks[sl][k].step(i,r,baseReg,miss,combined,l,k,sl?1:3);
    }
    assert(!input.read(r));
    if(argc>4){
        cout<<"name,pc,k,grain,m,uses,warm,changes,test,bad,lanes\n";
        vector<U> pcs;for(auto&[pc,p]:profile)if(p.passed||p.failed)pcs.push_back(pc);
        sort(pcs.begin(),pcs.end());
        for(U pc:pcs){
            auto&p=profile[pc];
            cout<<argv[2]<<",0x"<<hex<<pc<<dec<<","<<p.l.k<<","<<p.l.grain<<","<<p.m<<","<<p.l.sources<<","<<p.n<<","<<p.changes<<","<<p.passed<<","<<p.failed<<",";
            for(auto q:p.l.lane)cout<<unsigned(q)<<" ";
            cout<<"\n";
        }
        return 0;
    }
    cout<<"name,latency,records,misses,vec,eligible,recognized,failed,move,dup,unary,binary64,binarySmall,g8,g16,g32,g64,g128,ref,t_move,t_dup,t_unary,t_binary64,t_all,unresolved_store_update,status_like_store,vports,sports,fused,complements\n";
    for(int sl=0;sl<2;sl++){
        cout<<argv[2]<<","<<(sl?1:3)<<","<<n-warm<<","<<misses<<","<<vec<<","<<any<<","<<present<<","<<bad;
        for(int i=1;i<ALL;i++)cout<<","<<actions[i];
        for(int i=1;i<=16;i*=2)cout<<","<<bygrain[i];
        for(auto&c:clocks[sl])cout<<","<<c.lastRet-c.base;
        cout<<","<<ambiguousStore<<","<<flagStore<<","<<vports<<","<<sports<<","<<fuse<<","<<combinations;
        cout<<"\n";
    }
}
