// Differential randomized stress of the compact representation, independent
// ground truth via retained-set order statistics and per-byte exhaustive scan.
#include "rank.h"
#include <set>
#include <random>
#include <iostream>
using namespace std;
template<unsigned N,unsigned extra=2,bool planes=true> void exercise(u64 seed,int steps,int dropped,bool clustered) {
    mt19937_64 prng(seed);
    Ranks<N,extra,planes> d;
    array<TaggedStore,N> sq{};
    array<set<u64>,512> historical;
    u64 head=0,tail=0,writes=0,squashes=0,queries=0,accepted=0,hits=0,unknown=0;
    auto check_age=[&](unsigned k){
        auto& h=historical[k];
        while(!h.empty()&&*h.begin()<=head)h.erase(h.begin());
        Rank full{};
        int j=0;
        for(auto it=h.rbegin();it!=h.rend()&&j<3;it++)full[j++]=*it;
        auto r=d.read(k);
        if constexpr (planes)require(r==full,"wrong compressed rank");
        else {
            // Revived old rows may add phantom tags. No real tracked store
            // may be omitted unless covered by the overflow certificate.
            for(auto x:full)require(x==r[0]||x==r[1]||x<=r[2],"lost entry");
        }
    };
    auto address=[&](){
        unsigned limit=clustered?24:4096;
        return (prng()%4)*4096+prng()%limit;
    };
    auto width=[&](){return 1u<<(prng()%6);};
    for(int t=0;t<steps;t++){
        u64 action=prng()%100,active=tail-head;
        if(action<28&&active<N) {
            ++tail;sq[tail&(N-1)]={};
        } else if(action<50&&active){
            // Address resolves out of program order, permit arbitrary splitting.
            u64 id=tail-prng()%active;auto& s=sq[id&(N-1)];
            if(s.id)continue;
            s={id,address(),int(width())};writes++;
            for(u64 a=s.ea;a<s.ea+s.width;a=(a/8+1)*8){
                unsigned k=d.bucket(a);
                if(dropped&&prng()%dropped==0)d.skip(k,id);
                else {d.insert(k,id);historical[k].insert(id);}
                check_age(k);
            }
        } else if(action<58&&active){
            u64 newtail=head+prng()%active;
            for(u64 j=tail;j>newtail;j--)sq[j&(N-1)]={};
            tail=newtail;squashes++;
        } else if(action<72&&active){
            // Unresolved entries here are canceled no-ops.
            u64 newhead=head+1+prng()%min<u64>(active,6);
            for(u64 j=head+1;j<=newhead;j++)sq[j&(N-1)]={};
            head=newhead;d.release(head);check_age(prng()%512);
        } else {
            u64 before=head+1+prng()%(active+1),lo=address(),hi=lo+width();
            if(active&&prng()%3==0){
                auto& q=sq[(tail-prng()%active)&(N-1)];
                if(q.id){lo=q.ea;hi=q.ea+q.width;before=tail+1;}
            }
            for(u64 a=lo;a<hi;a=(a/8+1)*8){
                auto stop=min(hi,(a/8+1)*8);check_age(d.bucket(a));
                auto v=lookup<N>(d,sq,before,a,stop,prng()%2);queries++;
                if(v.slow()){unknown++;continue;}
                accepted++;hits+=bool(v.id);
                for(auto b=a;b<stop;b++) {
                    u64 answer=0;
                    for(const auto& s:sq)if(s.id<before&&s.ea<=b&&b<s.ea+s.width)answer=max(answer,s.id);
                    require(v.id==answer,"wrong fast witness");
                }
            }
        }
    }
    cout<<N<<","<<extra<<","<<planes<<","<<seed<<","<<steps<<","<<dropped<<","<<clustered<<","<<head<<","<<writes<<","<<squashes<<","<<queries<<","<<accepted<<","<<hits<<","<<unknown<<endl;
}
int main(int argc,char**argv)try{
    int steps=argc>1?stoi(argv[1]):500000;
    cout<<"slots,extra,planes,seed,steps_per_case,drop_mod,clustered,retired,writes,squashes,fragments,accepted,forwarded,slow\n";
    for(bool clustered:{false,true})for(int mod:{0,4}){
       exercise<4>(15,steps,mod,clustered);
       exercise<8>(7591,steps,mod,clustered);
       exercise<128>(415,steps,mod,clustered);
       exercise<256>(5561,steps,mod,clustered);
       exercise<4,1,false>(555,steps,mod,clustered);
       exercise<8,1,false>(778,steps,mod,clustered);
       exercise<128,1,false>(17,steps,mod,clustered);
       exercise<128,4,false>(41,steps,mod,clustered);
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
