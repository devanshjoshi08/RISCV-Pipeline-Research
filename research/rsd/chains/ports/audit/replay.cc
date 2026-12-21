// Independent reconstruction of physical requests from logged PCs and branch classes.
// No predictor or probe code is linked. Requires the original, little-endian logs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <vector>
using U=uint32_t;
using Q=uint64_t;
constexpr U mask(U bits){return (1u<<bits)-1;}
static U rotate(U x,U bits,U n){
    n%=bits;
    return ((x<<n)|(x>>(bits-n)))&mask(bits);
}
struct History {
    // Running XOR of the entire prefix in each of the five residue systems.
    // XOR off the prefix preceding the desired history rather than evicting each outgoing bit.
    U p=0,path=0,prefix[4096][13]{};
    void append(U pc,bool taken,U bits) {
        U word=(pc^(pc>>2))^taken, route=pc^(pc>>2)^(pc>>4);
        for(U j=0;j<bits;++j) {
            U prev=p;
            p=(p+1)%4096;
            for(U b:{7u,8u,10u,11u,12u})prefix[p][b]=rotate(prefix[prev][b],b,1)^((word>>j)&1);
            path=((path*2)^((route>>j)&127))&mask(27);
        }
    }
    U fold(U len,U width) const {
        return prefix[p][width]^rotate(prefix[(p+4096-len)%4096][width],width,len);
    }
};
struct Access { U bank,row,tag; };
using Set=std::array<Access,21>;
static Set request(Q pc,const History &h) {
    constexpr U enabled[]={2,6,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,26,28,32,36};
    constexpr U length[]={6,9,12,18,26,37,54,78,112,161,232,335,482,695,1002,1444,2081,3000};
    U begin0=(pc^(h.path&63))%10,begin1=(pc^h.path)%20;
    U ip=U(pc),seen=0;
    Set out;
    for(U j=0;j<out.size();++j){
        U idx=enabled[j],i=idx%2?idx:idx-1,len=length[(i-1)/2],width=i<13?8:12;
        U bank=j<6?(begin0+j)%10:10+(begin1+j-6)%20;
        assert(!(seen&(1u<<bank)));seen|=1u<<bank;
        U tag=(ip^h.fold(len,width)^(h.fold(len,width-1)<<1))&mask(width);
        U mix=h.path&mask(std::min(len,27u)),hi=mix/1024,lo=mix%1024;
        // Reference path mixer uses addition with unmasked high term,
        // including the history-26 case where hi can exceed ten bits.
        auto tilt=[&](U z){return (z*(1u<<i))%1024+z/(1u<<(10-i));};
        U path=i<10?tilt(lo^tilt(hi)):hi^lo;
        U row=(ip^(ip>>(1+std::abs(int(i)-10)))^h.fold(len,10)^path^(idx%2?0:tag))&1023;
        out[j]={bank,row,tag};
    }
    return out;
}
struct Write {
    U bank,row,core,changed;
    std::vector<std::pair<U,U>> owners;
};
struct Read { Set keys; U code[2]; };
struct Stage { std::vector<Write> writes; std::vector<Read> reads; };
static std::map<U,Stage> agenda;
static int current[30][1024];
static std::vector<U> possible[30][1024];
static U conflicts=0,narrow=0,ambiguous=0,unknown=0;
static Q score[2][5][4],count[2][6];
static void execute(Stage &s) {
    // Same-tick callbacks visit conditionals in program order. The log
    // enumerates enabled positions in increasing order within a callback.
    U low=0,high=~0u;
    for(auto &w:s.writes){
        auto &o=w.owners;
        conflicts+=o.size()>1;
        while(!o.empty()&&o.front().first<=low)o.erase(o.begin());
        assert(!o.empty());
        low=o.front().first;
    }
    for(auto it=s.writes.rbegin();it!=s.writes.rend();++it){
        auto &o=it->owners;
        while(!o.empty()&&o.back().first>=high)o.pop_back();
        assert(!o.empty());
        high=o.back().first;
    }
    for(auto &w:s.writes){
        narrow+=w.owners.size()>1;
        if(!w.changed)continue;
        auto &tag=current[w.bank][w.row];
        std::vector<U> t;
        for(auto z:w.owners)t.push_back(z.second);
        std::sort(t.begin(),t.end());
        t.erase(std::unique(t.begin(),t.end()),t.end());
        t.erase(std::remove(t.begin(),t.end(),U(tag)),t.end());
        assert(!t.empty());
        tag=t.size()==1?int(t[0]):-1;
        ambiguous+=tag<0;
        if(tag<0)possible[w.bank][w.row]=t;
    }
    for(auto &r:s.reads)for(U mode=0;mode<2;mode++) {
        U blocked=0,bypass=0,hit=0,confidence=0,unresolved=0;
        for(auto a:r.keys){
            bool collision=false,exact=false,core=false;
            for(auto &w:s.writes)if(a.bank==w.bank&&(!mode||a.row%4==w.row%4)){
                collision=true;
                exact|=a.row==w.row;
                core|=bool(w.core);
            }
            if(exact){bypass++;continue;}
            if(!collision)continue;
            blocked++;
            int tag=current[a.bank][a.row];
            if(tag<0){
                const auto &options=possible[a.bank][a.row];
                unresolved+=std::binary_search(options.begin(),options.end(),a.tag);
                continue;
            }
            if(U(tag)==a.tag){hit++;confidence+=!core;}
        }
        U c=r.code[mode];
        assert((c>>24)==blocked&&(c>>18&63)==bypass);
        assert(hit<=(c>>6&63)&&(c>>6&63)<=hit+unresolved);
        assert(confidence<=(c>>12&63)&&(c>>12&63)<=confidence+unresolved);
        unknown+=unresolved;
    }
}
int main(int argc,char **argv) {
    assert(argc==4);
    FILE *in=fopen(argv[1],"rb"),*pred=fopen(argv[2],"rb"),*updates=fopen(argv[3],"rb");
    assert(in&&pred&&updates);
    U tick=0,x[2],n=0,tag=0,sign=0,mag=0,weak=0,extra1=0,extra4=0;
    while(fread(x,sizeof(x),1,updates)==1) {
        assert(x[0]>=tick&&x[1]<(1u<<18));
        tick=x[0];
        U code=x[1],bank=code%32,row=code>>5&1023;
        assert(bank<30);
        bool changed=code>>15&1,flip=code>>16&1,core=changed||flip,a=false,b=false;
        auto &batch=agenda[tick].writes;
        for(auto &prev:batch)if(prev.bank==bank){
            a=true;b|=prev.row%4==row%4;
        }
        n++;tag+=changed;sign+=flip;mag+=!core;weak+=!core&&bool(code>>17);
        extra1+=a;extra4+=b;
        batch.push_back({bank,row,core,changed,{}});
    }
    assert(feof(updates));
    Q t[7];
    U arch=0,cond=0,measured=0,errs=0;
    History h;
    while(fread(t,sizeof(t),1,in)==1) {
        U kind=t[1]>>32&255;
        arch+=t[1]>>48&1;
        bool indirect=kind==5||kind==10||kind==11,conditional=kind==3;
        if(!indirect&&!conditional&&kind!=4&&kind!=9)continue;
        bool truth=!conditional||bool(t[1]>>52&1);
        if(conditional){
            U fetch=t[4]>>32,end=U(t[4]);
            auto keys=request(t[0],h);
            auto wr=agenda.find(end);
            if(wr!=agenda.end())for(auto &w:wr->second.writes)for(U j=0;j<keys.size();++j){
                auto a=keys[j];
                if(a.bank==w.bank&&a.row==w.row)w.owners.emplace_back(cond*21+j+1,a.tag);
            }
            assert(fread(x,sizeof(x),1,pred)==1);
            auto rd=agenda.find(fetch);
            if(rd!=agenda.end())rd->second.reads.push_back({keys,{x[0],x[1]}});
            cond++;
            bool miss=t[6]!=0;
            if(arch>400000){measured++;errs+=miss;}
            for(U mode=0;mode<2;mode++){
                U c=x[mode],hits=c>>6&63,part=c>>12&63,bypass=c>>18&63,blocked=c>>24;
                bool vote=c>>5&1;
                assert((vote!=truth)==miss&&part<=hits&&hits<=blocked&&blocked+bypass<=21);
                if(rd==agenda.end())assert((c>>6)==0);
                if(!part)assert((c&31)==(c&1)*31);
                if(part==hits)assert((c>>4&1)==vote);
                if(arch<=400000)continue;
                auto &u=count[mode];
                u[0]+=blocked;u[1]+=bypass;u[2]+=hits;u[3]+=part;u[4]+=hits!=0;u[5]+=part!=0;
                for(U k=0;k<5;k++){
                    bool shadow=c>>k&1;
                    auto &v=score[mode][k];
                    if(shadow==vote)continue;
                    assert(hits);
                    v[miss]++;
                    v[2+miss]+=end-fetch;
                }
            }
        }
        h.append(U(t[0]),truth,indirect?3:2);
    }
    assert(feof(in)&&getc(pred)==EOF&&arch==2400000);
    for(auto &kv:agenda)execute(kv.second);
    assert(unknown==0);
    printf("%u %u %u %u %u %u %u %u %u %u %u %u %u %u\n",measured,errs,cond,n,tag,sign,mag,weak,extra1,extra4,conflicts,narrow,ambiguous,unknown);
    for(U j=0;j<2;j++) {
        for(Q z:count[j])printf("%llu ",(unsigned long long)z);
        puts("");
        for(auto &r:score[j]){
            for(Q z:r)printf("%llu ",(unsigned long long)z);
            puts("");
        }
    }
}
