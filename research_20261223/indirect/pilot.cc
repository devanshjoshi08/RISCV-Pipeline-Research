#include "../frontend/edges.h"
#include "ittage.h"
#include <cassert>
using namespace std;
// 0 reference-style unconditional events with returns as targets
// 1 reference history but treat returns as known
// 2 all taken, no return target training
// 3 all control edges, no return target training
// 4 indirect jumps/calls only
// 5 last-target alone, unbounded
static IPREDICTOR bp[5]; // zero initialization includes the partly cleared ghist array
struct Counts{
#define SUM(F) F(n) F(cold) F(new_target) F(new_pair) F(peerseen) F(remote) F(last) F(last2) F(last4) F(last8) F(last16) F(last32) F(last64) F(glob8) F(glob64) F(localpc) F(kernel) F(baseline) F(common) F(any) F(single) F(base_only)
#define FLD(f) long f=0;
SUM(FLD)
    long miss[6]{},top[6]{};
    void emit(string name,u64 pc,int kind,int length,bool header){
        if(header) cout<<"trace,pc,kind,measured";
        else cout<<name<<",0x"<<hex<<pc<<dec<<","<<kind<<","<<length;
#define W(f) if(header)cout<<"," #f;else cout<<','<<f;
        SUM(W)
        for(int j=0;j<6;j++)if(header)cout<<",m"<<j;else cout<<','<<miss[j];
        for(int j=0;j<6;j++)if(header)cout<<",x"<<j;else cout<<','<<top[j];
        cout<<'\n';
    }
};
struct Stack{
    vector<u64> keys;
    unordered_set<u64> seen;
    int visit(u64 x){
        bool fresh=seen.emplace(x).second;
        int d=0;
        while(d<int(keys.size())&&keys[d]!=x)++d;
        if(d==int(keys.size())){
            if(d>=64)keys.pop_back();keys.insert(keys.begin(),x);
            return fresh?-1:65;
        }
        rotate(keys.begin(),keys.begin()+d,keys.begin()+d+1);return d;
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    if(string(argv[1])=="header"){Counts().emit("",0,0,0,true);return 0;}
    auto edges=read_edges(argv[1]);int lim=atoi(argv[3]);const int skip=500000;
    map<pair<u64,int>,Counts>cnt;
    for(int k:{int(NONE),int(ICALL),int(IJMP)})cnt[{0,k}]=Counts{};
    unordered_map<u64,Stack> local;
    Stack global;
    unordered_map<u64,u64>owner;
    u64 prevpc=0;
    for(const auto&e:edges){
        bool ind=e.kind==IJMP||e.kind==ICALL;
        if(!ind){
            for(int j=0;j<4;j++){
                if(j==0&&e.kind==RET){
                    bp[j].GetPrediction(e.pc);bp[j].UpdatePredictor(e.pc,e.next);continue;
                }
                if(e.kind==JMP||e.kind==CALL||e.kind==RET||j==3||(j==2&&e.taken))bp[j].TrackOtherInst(e.pc,e.next);
            }
            continue;
        }
        auto&l=local[e.pc];bool cold=l.keys.empty();
        u64 y=e.next;
        u64 guess[6]{};
        int misses=0;
        for(int j=0;j<5;j++){
            guess[j]=bp[j].GetPrediction(e.pc);
            bp[j].UpdatePredictor(e.pc,e.next);
            misses+=guess[j]!=y;
        }
        guess[5]=cold?0:l.keys[0];misses+=guess[5]!=y;
        int ld=l.visit(y),gd=global.visit(y);
        bool peer=owner.count(y)&&owner[y]!=e.pc;
        if(e.id>=skip)for(auto key:{pair<u64,int>{0,NONE},{0,e.kind},{e.pc,e.kind}}){
            auto &c=cnt[key];c.n++;c.baseline+=guess[1]!=y;
            c.kernel+=e.pc>>63;c.common+=misses==6;c.any+=misses>0;c.single+=misses==1;
            for(int j=0;j<6;j++){
                c.miss[j]+=guess[j]!=y;
                c.top[j]+=misses==5&&guess[j]==y;
            }
            if(guess[1]==y)continue;
            c.cold+=cold;c.new_target+=gd<0;c.new_pair+=ld<0;c.peerseen+=peer;
            c.remote+=ld<0&&gd>=0;c.localpc+=prevpc==e.pc;
            c.last+=ld==0;c.last2+=ld>=0&&ld<2;c.last4+=ld>=0&&ld<4;c.last8+=ld>=0&&ld<8;
            c.last16+=ld>=0&&ld<16;c.last32+=ld>=0&&ld<32;c.last64+=ld>=0&&ld<64;
            c.glob8+=gd>=0&&gd<8;c.glob64+=gd>=0&&gd<64;c.base_only+=misses==1;
        }
        prevpc=e.pc;owner[y]=e.pc;
    }
    for(auto&[key,c]:cnt)if(!key.first||c.baseline>=25)c.emit(argv[2],key.first,key.second,lim-skip,false);
}
