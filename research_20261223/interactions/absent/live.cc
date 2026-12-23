#include "../../frontier/trace.hh"
#include "../champ.hh"
#include <algorithm>
#include <bit>
#include <deque>
using namespace std;
// Dynamic values here are for labels only. Candidate identities and confidence
// depend only on older observations, with an explicit delayed training queue.
struct Word{U val=0,pc=0;int at=-1;bool load=false;};
struct Rule{
    U last=0;int changes=0,score=0;
    void update(bool match,U v){
        if(!match){score=max(0,score-8);if(!score)changes=0;return;}
        changes+=score&&last!=v;score=min(63,score+1);last=v;
    }
    bool offer(int minscore)const{return score>=minscore&&changes>=2;}
};
struct Frame{
    U prev=0,delta=0,avd=0;
    int n=0;
    array<Rule,31> regs;
    unordered_map<int,Rule> positions;
    bool easy(U ea,U v,bool load){
        bool hit=n&&(prev==v||(n>1&&prev+delta==v)||(load&&ea+avd==v));
        delta=v-prev;prev=v;avd=v-ea;n++;return hit;
    }
};
struct Pending{
    int at;Frame*f;U value;uint32_t matches;
    vector<int> distances;
};
#define COLS(X) X(all) X(vary) X(known) X(oracle) X(oracle_pre) X(oracle_unseen) X(oracle_residual) X(oracle_far) X(ok) X(bad) X(changed) X(error) X(oldmem) X(memory) X(unstable) X(fresh) X(negative) X(holder) X(onpath) X(plus) X(minus) X(unique) X(wrong) X(cold) X(escape) X(inplace)
struct Counts{
#define DECL(t) U t=0;
    COLS(DECL)
#undef DECL
    void show()const{
#define DECL(t) cout<<","<<t;
    COLS(DECL)
#undef DECL
    }
};
int main(int argc,char**argv){
    int count=atoi(argv[3]),warm=count/3,lag=argc>4?atoi(argv[4]):64,cut=argc>5?atoi(argv[5]):8,depth=argc>6?atoi(argv[6]):128;
    Source source(argv[1]);Rec r;array<Word,31> words;
    vector<Word> window(depth+1);
    Cache<64,8> l1;
    unordered_map<U,Frame> table;
    unordered_map<U,U> memory[4];
    deque<Pending> pending;array<Counts,2> results{};
    unordered_map<U,deque<int>> recent;
    for(int i=0;i<count;i++){
        assert(source.read(r));
        while(!pending.empty()&&pending.front().at+lag<=i){
            auto&s=pending.front();
            for(int k=0;k<31;k++)s.f->regs[k].update((s.matches>>k)&1,s.value);
            auto&dist=s.f->positions;
            for(auto&[k,score]:dist)score.update(find(s.distances.begin(),s.distances.end(),k)!=s.distances.end(),s.value);
            for(auto d:s.distances)if(!dist.contains(d))dist[d].update(true,s.value);
            pending.pop_front();
        }
        bool load=r.scalarload(),alu=r.alu()&&r.nout==1&&r.out[0]<31;
        bool miss=false;
        if(r.kind==1||r.kind==2){
            miss=!l1.access(r.ea>>6);
            if(r.kind==2)for(auto&table:memory)table.erase(r.ea);
        }
        unsigned input=0;
        for(int j=0;j<r.nin;j++)if(r.in[j]<31)input|=1u<<r.in[j];
        if(load||alu){
            U value=r.v[0].lo;auto&state=table[r.pc];bool seen=false;
            if(load){auto&hist=memory[countr_zero(unsigned(r.size))];auto it=hist.find(r.ea);seen=it!=hist.end()&&it->second==value;hist[r.ea]=value;}
            bool easy=state.easy(r.ea,value,load);
            unsigned mask=0;int best=-1;bool prior=false,far=false;
            for(int k=0;k<31;k++)if(words[k].at>=0){
                if(words[k].val==value){mask|=1u<<k;prior|=!(input>>k&1);far|=words[k].at+depth<i;}
                auto&s=state.regs[k];
                if(!s.offer(cut))continue;
                if(best<0||s.score>state.regs[best].score||(s.score==state.regs[best].score&&words[k].at>words[best].at))best=k;
            }
            bool position=false;
            for(auto&[k,s]:state.positions)if(s.offer(cut)&&i>=k&&window[(i-k)%(depth+1)].at==i-k){position=true;break;}
            vector<int> ds;
            auto it=recent.find(value);
            if(it!=recent.end())for(int t:it->second)ds.push_back(i-t);
            pending.push_back({i,&state,value,mask,move(ds)});
            if(i>=warm){
                auto&z=results[int(load)];z.all++;z.vary+=!easy;z.known+=seen;
                z.oracle+=bool(mask);z.oracle_pre+=mask&&!easy;z.oracle_unseen+=mask&&!easy&&!seen;
                z.oracle_residual+=mask&&!easy&&!seen&&!position;z.oracle_far+=far&&!easy&&!seen&&!position;
                if(best>=0){
                    bool hit=words[best].val==value;
                    z.ok+=hit;z.bad+=!hit;
                    if(!easy){
                        z.changed+=hit;z.error+=!hit;
                        z.oldmem+=hit&&seen;z.memory+=hit&&miss;
                    }
                    if(!position){
                        z.plus+=hit;z.minus+=!hit;
                        if(!easy&&!seen){
                            z.unique+=hit;z.wrong+=!hit;z.cold+=miss&&hit;
                            z.holder+=hit&&words[best].load;
                            z.onpath+=hit&&(input>>best&1);
                            z.inplace+=hit&&best==r.out[0];
                            z.escape+=hit&&words[best].at+depth<i;
                        }
                    }
                }
            }
        }
        if(i>=depth){
            auto&x=window[(i-depth)%(depth+1)];
            if(x.at==i-depth){auto it=recent.find(x.val);assert(it!=recent.end()&&it->second.front()==x.at);it->second.pop_front();if(it->second.empty())recent.erase(it);}
        }
        auto&now=window[i%(depth+1)];now={};
        for(int j=0;j<r.nout;j++)if(r.out[j]<31){
            words[r.out[j]]={r.v[j].lo,r.pc,i,r.kind==1};
            if(r.nout==1){now=words[r.out[j]];recent[now.val].push_back(i);}
        }
    }
    cout<<"name,load,n,lag,cut,depth";
#define HEAD(t) cout<<"," #t;
    COLS(HEAD)
#undef HEAD
    cout<<"\n";
    for(int k=0;k<2;k++){cout<<argv[2]<<","<<k<<","<<count-warm<<","<<lag<<","<<cut<<","<<depth;results[k].show();cout<<"\n";}
}
