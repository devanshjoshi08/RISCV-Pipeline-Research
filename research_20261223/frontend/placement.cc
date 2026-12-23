// Conditional locality of large BTB accesses, not timing or a hardware specification.
// Each request is a taken-PC miss in a small PC BTB. A tag lookup and a target RAM
// may be split. Experiment with target RAM row order, keeping identical tag contents.
// Reordering uses immediate perfect bidirectional pointers and ignores write bandwidth.
#include "edges.h"
using namespace std;
struct Tags{
    struct Way{u64 pc=~0ull;int id;};
    using Set=array<Way,8>; vector<Set> sets;int size;
    explicit Tags(int n):sets(n/8),size(n){int q=0;for(auto& s:sets)for(auto& e:s)e.id=q++;}
    pair<bool,int> probe(u64 pc){auto& s=sets[mix(pc)&(sets.size()-1)];int j=0;
        for(;j<8&&s[j].pc!=pc;++j){}
        bool hit=j!=8;if(!hit)j=7;
        int id=s[j].id;
        for(;j>0;--j)s[j]=s[j-1];
        s[0]={pc,id};return {hit,id};}
};
struct Policy{
    vector<int> pos,slot;
    int tail=0,limit,prev=-1;
    Policy(int n):pos(n),slot(n),limit(n){for(int i=0;i<n;i++)pos[i]=slot[i]=i;}
    int access(int id,int mode,bool hit){
        int orig=pos[id],dest=orig;
        if((mode==1&&!hit)||mode==2)dest=tail++%limit;
        if(mode==3&&prev!=-1)dest=(prev+1)%limit;
        if(mode==4&&prev!=-1&&(prev%4!=3))dest=prev+1;
        if(mode==5&&prev!=-1&&(prev%8!=7))dest=prev+1;
        swap(pos[id],pos[slot[dest]]);
        swap(slot[orig],slot[dest]);prev=dest;return dest;
    }
};
struct Stats{
    u64 m=0,h=0,k=0,kh=0,kring=0,br=0;
    u64 adj=0,row4=0,row8=0,any4=0,any8=0,anyp=0,perfect=0;
    u64 markov=0,log1=0,log4=0,log8=0,calls=0,rets=0,conds=0;
    u64 next=0,within4=0,within8=0;
};
int main(int argc,char**argv){
    if(argc!=6)return 1;
    auto a=read_edges(argv[1]);int n=stoi(argv[3]),warm=500000,c1=stoi(argv[4]),c2=stoi(argv[5]);
    Tags l1(c1),l2(c2);
    vector<u64> mem;
    unordered_map<u64,int> last;
    array<Stats,6> st{};
    vector<Policy> pol;
    for(int j=0;j<6;++j)pol.emplace_back(c2);
    vector<int> prevpos(6,-1);
    // Keep a set of predicted PC identities for up to the previous eight misses.
    vector<u64> pcbyid(c2,~0ull);
    vector<array<array<u64,8>,8>> ahead(6);
    vector<array<array<u64,8>,8>> seq(6);
    array<array<u64,8>,8> log_pred{};
    int last_i=-1;
    bool prevhit=false;
    int prevkind=OTHER;
    for(auto&e:a)if(e.taken){
        if(l1.probe(e.pc).first)continue;
        auto [hit,id]=l2.probe(e.pc);
        int i=mem.size();
        auto p=last.find(e.pc);
        int idx=p==last.end()?-1:p->second;
        bool markov=last_i>=0&&last_i+1<i&&mem[last_i+1]==e.pc;
        bool log1=log_pred[(i+7)%8][0]==e.pc;
        bool log4=false,log8=false;
        for(int d=1;d<=8;d++){
            bool yes=log_pred[(i+8-d)%8][d-1]==e.pc;
            log4|=yes&&d<=4;log8|=yes;
        }
        for(int j=0;j<6;j++){
            auto& s=st[j];auto& r=pol[j];int pos=r.pos[id];
            int prev=prevpos[j];
            if(e.id>=u32(warm)){
                s.m++; s.k+=bool(e.pc>>63);
                s.br+=e.broken;
                if(hit){
                    s.h++;s.kh+=bool(e.pc>>63);
                    s.calls+=prevkind==CALL||prevkind==ICALL;s.rets+=prevkind==RET;s.conds+=prevkind==COND;
                    s.adj+=prevhit&&((prev+1)%c2==pos);
                    s.row4+=prevhit&&((prev>>2)==(pos>>2));
                    s.row8+=prevhit&&((prev>>3)==(pos>>3));
                    s.markov+=markov;s.log1+=log1;s.log4+=log4;s.log8+=log8;
                    bool any4=false,any8=false,anyp=false;
                    for(int d=1;d<=8;++d){
                        auto& t=ahead[j][(i+8-d)%8];auto& f=seq[j][(i+8-d)%8];
                        for(int b=0;b<8;++b)if(t[b]==e.pc){any4|=d<=4&&b<4;any8=true;}
                        for(int b=0;b<4;++b) if(d<=4&&f[b]==e.pc)anyp=true;
                    }
                    s.any4+=any4;s.any8+=any8;s.anyp+=anyp;
                    s.perfect+=prevhit;
                }
            }
            // Capture the row as it existed BEFORE this access reorders it.
            for(int b=0;b<8;b++){
                int offset=b<4?((pos&~3)+b):(((pos&~3)^4)+(b-4));
                ahead[j][i%8][b]=hit?pcbyid[r.slot[offset]]:~0ull;
                seq[j][i%8][b]=hit?pcbyid[r.slot[(pos+b+1)%c2]]:~0ull;
            }
            r.access(id,j,hit);prevpos[j]=pos;
        }
        // A stand-alone circular miss history (duplicates permitted, one 13b pointer per event).
        for(int b=0;b<8;b++){
            log_pred[i%8][b]=(hit&&idx>=0&&idx+1+b<i&&i-idx<=c2)?mem[idx+1+b]:~0ull;
        }
        pcbyid[id]=e.pc;prevhit=hit;prevkind=e.kind;
        last[e.pc]=i;last_i=idx;
        mem.push_back(e.pc);
    }
    for(int j=0;j<6;++j){
        auto& s=st[j];
        cout<<argv[2]<<","<<n-warm<<","<<c1<<","<<c2<<","<<j<<","<<s.m<<","<<s.h<<","<<s.k<<","<<s.kh<<","<<s.br<<","<<s.adj<<","<<s.row4<<","<<s.row8<<","<<s.any4<<","<<s.any8<<","<<s.anyp<<","<<s.perfect<<","<<s.markov<<","<<s.log1<<","<<s.log4<<","<<s.log8<<","<<s.calls<<","<<s.rets<<","<<s.conds<<"\n";
    }
}
