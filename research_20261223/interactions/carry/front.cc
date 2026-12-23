// Reused call-line bytes as a carrier of the next control after a return.
// This is an opportunity bound, with oracle predecode of same-line bytes.
#include "../../frontend/edges.h"
#include <cassert>
#include <deque>
using namespace std;
template<int N,bool hash=true>struct LRU{
    struct Slot{u64 key=0;unsigned age=0;};
    array<array<Slot,8>,N/8>bank{};
    unsigned tick=0;
    bool hit(u64 addr,bool install=true){
        auto&s=bank[(hash?mix(addr):addr)%(N/8)];auto victim=s.begin();
        for(auto it=s.begin();it!=s.end();++it){
            if(it->age&&it->key==addr){it->age=++tick;return true;}
            if(it->age<victim->age)victim=it;
        }
        if(install)*victim={addr,++tick};
        return false;
    }
};
struct Saved {u64 pc=0,slot=0,target=0;int kind=0;};
struct CallRec {Edge call;Saved guess;bool recent;};
struct Seen {bool l0,l1,l2,line;};
struct Back {CallRec caller;Edge ret;bool hit;};
struct Run{
    LRU<128> b0;LRU<1024>b1;LRU<8192>b2;
    LRU<2048>line;LRU<512,false>ic;LRU<256>recent;
    deque<CallRec>stack;
    unordered_map<u64,Saved>last;
    map<string,u64> n;
    Back back{};
    u64 cursor=0;
    static constexpr const char*names[]={"jmp","ind","cond","call","icall","ret","other","none"};
    bool is_call(int k,bool extra){return k==CALL||k==ICALL||(k==OTHER&&extra);}
    void sample(const Edge&e,bool roi,Seen hits,bool hot){
        auto [caller,ret,rhit]=back;
        if(!ret.pc)return;
        auto cpc=caller.call.pc;
        if(e.broken||e.start!=ret.next||e.pc<ret.next||e.pc-ret.next>4095)return;
        bool known=e.kind==JMP||e.kind==CALL||e.kind==RET;
        bool cond=e.kind==COND;
        auto guess=caller.guess;
        bool learned=guess.pc&&guess.pc==ret.next&&guess.slot==e.pc&&guess.kind==e.kind&&(e.kind==RET||guess.target==e.next);
        bool same=((ret.next-1)>>6)==(e.pc>>6);
        bool close=(e.pc>>5)==(ret.next>>5);
        bool fits=(e.pc&63)<=((e.kind==RET)?63:((e.kind==JMP||e.kind==CALL)?59:58));
        bool enough=ret.id-caller.call.id>=32;
        bool short_program=e.id-ret.id<=8;
        last[cpc]={ret.next,e.pc,e.next,e.kind};recent.hit(cpc);
        if(!roi)return;
        n["sites"]++;
        if(!e.taken)return;
        n["taken"]++;
        if(!known&&!cond)return;
        n["seen_taken"]++;
        n["seen_miss8k"]+=!hits.l2;
        if(!same)return;
        n["same"]++;n["same_miss8k"]+=!hits.l2;
        if(!known){n["same_cond"]++;n["same_cond_miss8k"]+=!hits.l2;return;}
        n["uncond"]++;
        n["short"]+=short_program&&close;
        n["uncond_miss8k"]+=!hits.l2;
        if(!fits)return;
        n["fits"]++;
        n["fit_miss128"]+=!hits.l0;
        n["fit_miss1024"]+=!hits.l1;
        n["fit_miss8k"]+=!hits.l2;
        n["fit_prev_miss"]+=!learned;
        n["fit_miss8k_imiss"]+=!hits.l2&&!hot;
        n["fit_miss8k_lmiss"]+=!hits.l2&&!hits.line;
        n["fit_imiss"]+=!hot;
        n["fit_ready"]+=enough;
        n["fit_early"]+=rhit;
        n["fit_chain"]+=e.kind==RET;
        n["fit_short"]+=short_program&&close;
        n["fit_short_chain"]+=e.kind==RET&&short_program&&close;
        if(!enough||!rhit||!short_program||!close)return;
        n["core"]++;
        n[names[e.kind]]++;
        n["core_user"]+=!(e.pc>>63);
        n["core_miss128"]+=!hits.l0;
        n["core_miss1024"]+=!hits.l1;
        n["core_miss8k"]+=!hits.l2;
        n["core_imiss"]+=!hot;
        n["core_miss_line"]+=!hits.line;
        n["core_prev_miss"]+=!learned;
        n["core_256_miss"]+=!(learned&&caller.recent);
        n["core_miss128_prev_miss"]+=!hits.l0&&!learned;
        n["core_miss128_256_miss"]+=!hits.l0&&!(learned&&caller.recent);
        n["core_miss8k_imiss"]+=!hits.l2&&!hot;
        n["core_miss8k_lmiss"]+=!hits.l2&&!hits.line;
        n["core_miss8k_lmiss_imiss"]+=!hits.l2&&!hits.line&&!hot;
    }
    void play(const vector<Edge>&edges,unsigned total,bool extra){
        n["instructions"]=total-500000;
        const char*fields="sites taken seen_taken seen_miss8k same same_miss8k same_cond same_cond_miss8k uncond short uncond_miss8k fits fit_miss128 fit_miss1024 fit_miss8k fit_prev_miss fit_miss8k_imiss fit_miss8k_lmiss fit_imiss fit_ready fit_early fit_chain fit_short fit_short_chain core jmp call ret core_user core_miss128 core_miss1024 core_miss8k core_imiss core_miss_line core_prev_miss core_256_miss core_miss128_prev_miss core_miss128_256_miss core_miss8k_imiss core_miss8k_lmiss core_miss8k_lmiss_imiss matched unmatched calls rets misses128 misses1024 misses8k";
        string f;
        for(const char*t=fields;;++t){
            if(*t==' '||!*t){n[f]=0;f.clear();if(!*t)break;}
            else f+=*t;
        }
        for(auto&e:edges){
            auto kind=e.kind;
            bool roi=e.id>=500000;
            bool hot=false;
            if(e.broken||e.pc<cursor||e.pc-cursor>4095)cursor=e.start;
            if(e.pc<cursor||e.pc-cursor>4095)cursor=e.pc;
            bool linehit=false;
            for(auto l=cursor>>6;l<=e.pc>>6;++l){
                hot=ic.hit(l);
                linehit=line.hit(l,false);
            }
            Seen hits{b0.hit(e.pc,e.taken),b1.hit(e.pc,e.taken),b2.hit(e.pc,e.taken),linehit};
            if(e.taken)line.hit(e.pc>>6);
            if(roi&&e.taken){
                n["misses128"]+=!hits.l0;n["misses1024"]+=!hits.l1;n["misses8k"]+=!hits.l2;
            }
            sample(e,roi,hits,hot);back={};
            if(e.taken&&is_call(kind,extra)){
                if(stack.size()==64)stack.pop_front();
                stack.push_back({e,last[e.pc],recent.hit(e.pc,false)});
                n["calls"]+=roi;
            }else if(kind==RET){
                n["rets"]+=roi;
                if(!stack.empty()){
                    auto prev=stack.back();stack.pop_back();
                    u64 bytes=e.next-prev.call.pc;
                    if(bytes>=2&&bytes<=15){
                        back={prev,e,hits.l2};n["matched"]+=roi;
                    }else n["unmatched"]+=roi;
                }else n["unmatched"]+=roi;
            }
            cursor=e.next;
        }
    }
};
int main(int argc,char**argv){
    assert(argc==4);
    auto edges=read_edges(argv[1]);
    Run r;r.play(edges,stoi(argv[2]),stoi(argv[3]));
    for(auto [k,v]:r.n)cout<<k<<','<<v<<'\n';
}
